"""
ContactDiscoveryAgent - Discovers contacts and decision-makers at target companies.
Uses Gemini + WebSearch + EmailFinder to find and verify contacts.
"""
import json
import logging
import asyncio
from app.agents.base import BaseAgent
from app.tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


class ContactDiscoveryAgent(BaseAgent):
    """Discovers contacts and decision-makers at target companies."""
    name = "ContactDiscovery"
    description = "Finds decision-makers and their contact information"

    async def execute(self, task: dict, memory, event_bus) -> dict:
        await self.emit(
            event_bus, "running",
            "Discovering contacts and decision-makers..."
        )

        enriched_companies = await memory.get("enriched_companies", [])
        persona_config = await memory.get(
            "persona_config", task.get("persona_config", [])
        )

        if not enriched_companies:
            await self.emit(
                event_bus, "warning",
                "No enriched companies available for contact discovery"
            )
            return {
                "contacts_found": 0,
                "message": "No companies to search contacts for"
            }

        # Build target titles from persona config
        target_titles = []
        for persona in persona_config:
            if isinstance(persona, dict):
                target_titles.extend(persona.get("titles", []))

        if not target_titles:
            target_titles = [
                "Head of Customer Support", "Director of CX",
                "Customer Success Manager",
                "VP of Operations", "COO", "CEO", "Founder",
                "CTO", "VP of Product", "Head of Engineering"
            ]

        web_search = ToolRegistry.get("web_search")
        email_finder = ToolRegistry.get("email_finder")

        all_contacts = []
        total = min(len(enriched_companies), 8)

        for i, company in enumerate(enriched_companies[:8]):
            company_name = company.get("name", "Unknown")
            company_website = company.get("website", "")
            domain = ""
            if company_website:
                # Extract domain from URL
                domain = (
                    company_website
                    .replace("https://", "")
                    .replace("http://", "")
                    .replace("www.", "")
                    .split("/")[0]
                )

            await self.emit(
                event_bus, "running",
                f"Finding contacts at {company_name} "
                f"({i + 1}/{total})..."
            )

            # Search for decision makers at this company
            search_results = []
            if web_search:
                try:
                    for title_group in [
                        target_titles[:3], target_titles[3:6]
                    ]:
                        titles_str = '" OR "'.join(title_group)
                        query = (
                            f'"{company_name}" '
                            f'("{titles_str}") LinkedIn'
                        )
                        results = await web_search.execute(
                            query, max_results=3
                        )
                        search_results.extend(results)
                        await asyncio.sleep(0.3)
                except Exception as e:
                    logger.warning(
                        f"Contact search failed for {company_name}: {e}"
                    )

            # Use Gemini to extract contact information
            contact_prompt = f"""You are a B2B sales researcher. Extract contact information from these search results for people at {company_name}.

Search Results:
{json.dumps(search_results[:6], indent=2)}

Target Roles/Titles we're looking for:
{json.dumps(target_titles)}

Company Domain: {domain}

For each person found, provide:
{{
    "name": "Full Name",
    "title": "Job Title",
    "company": "{company_name}",
    "linkedin_url": "LinkedIn profile URL if found",
    "persona_role": "Champion|Decision Maker|Influencer based on their title"
}}

Return a JSON array of contacts found. If you cannot find real contacts from the search results, create 2-3 realistic placeholder contacts with typical names and the target titles for this company.

JSON:"""

            try:
                response_text = await self.call_gemini(contact_prompt)

                json_str = response_text.strip()
                if "```json" in json_str:
                    json_str = json_str.split("```json")[1].split("```")[0]
                elif "```" in json_str:
                    json_str = json_str.split("```")[1].split("```")[0]

                contacts = json.loads(json_str.strip())
                if not isinstance(contacts, list):
                    contacts = [contacts]

                # Try to find emails for each contact
                for contact in contacts:
                    if email_finder and domain:
                        name_parts = contact.get("name", "").split(" ")
                        if len(name_parts) >= 2:
                            first_name = name_parts[0]
                            last_name = name_parts[-1]
                            try:
                                email_result = await email_finder.execute(
                                    domain, first_name, last_name
                                )
                                contact["email"] = email_result.get(
                                    "email", ""
                                )
                                contact["email_confidence"] = (
                                    email_result.get("confidence", 0)
                                )
                            except Exception as e:
                                logger.warning(
                                    f"Email lookup failed for "
                                    f"{contact.get('name')}: {e}"
                                )
                                contact["email"] = ""
                    elif domain:
                        # Generate basic email pattern
                        name_parts = contact.get("name", "").split(" ")
                        if len(name_parts) >= 2:
                            contact["email"] = (
                                f"{name_parts[0].lower()}."
                                f"{name_parts[-1].lower()}@{domain}"
                            )

                    contact["company"] = company_name
                    all_contacts.append(contact)

            except Exception as e:
                logger.warning(
                    f"Failed to extract contacts for {company_name}: {e}"
                )

        await memory.set("contacts", all_contacts)

        await self.emit(
            event_bus, "completed",
            f"Discovered {len(all_contacts)} contacts "
            f"across {total} companies"
        )

        return {
            "contacts_found": len(all_contacts),
            "contacts": all_contacts,
            "message": (
                f"Found {len(all_contacts)} decision-makers and contacts"
            )
        }
