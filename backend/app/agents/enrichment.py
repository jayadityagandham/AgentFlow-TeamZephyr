"""
EnrichmentAgent - Enriches company profiles with detailed information.
Uses Gemini + WebSearch to gather tech stack, revenue, employees, etc.
"""
import json
import logging
import asyncio
from app.agents.base import BaseAgent
from app.tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


class EnrichmentAgent(BaseAgent):
    """Enriches company profiles with detailed information."""
    name = "CompanyEnrichment"
    description = "Enriches matched companies with detailed profile data"

    async def execute(self, task: dict, memory, event_bus) -> dict:
        await self.emit(
            event_bus, "running",
            "Enriching company profiles with detailed data..."
        )

        matched_companies = await memory.get("matched_companies", [])

        if not matched_companies:
            await self.emit(
                event_bus, "warning",
                "No matched companies to enrich"
            )
            return {
                "enriched_count": 0,
                "message": "No companies to enrich"
            }

        web_search = ToolRegistry.get("web_search")
        enriched_companies = []
        total = min(len(matched_companies), 10)

        for i, company in enumerate(matched_companies[:10]):
            company_name = company.get("name", "Unknown")
            await self.emit(
                event_bus, "running",
                f"Enriching {company_name} ({i + 1}/{total})..."
            )

            # Search for additional company info
            additional_info = []
            if web_search:
                try:
                    results = await web_search.execute(
                        f"{company_name} company info employees revenue",
                        max_results=3
                    )
                    additional_info.extend(results)
                    await asyncio.sleep(0.3)

                    tech_results = await web_search.execute(
                        f"{company_name} technology stack tools",
                        max_results=2
                    )
                    additional_info.extend(tech_results)
                    await asyncio.sleep(0.3)
                except Exception as e:
                    logger.warning(
                        f"Search failed for {company_name}: {e}"
                    )

            # Use Gemini to synthesize enrichment data
            enrich_prompt = f"""You are a B2B sales researcher. Enrich this company profile with available information.

Company: {company_name}
Known Info: {json.dumps(company, indent=2)}

Additional Search Results:
{json.dumps(additional_info[:5], indent=2)}

Provide enriched company profile as JSON:
{{
    "name": "{company_name}",
    "industry": "primary industry",
    "employee_count": estimated_number_or_null,
    "estimated_revenue": "estimated revenue range string",
    "website": "company website URL if found",
    "description": "2-3 sentence company description",
    "growth_signals": ["signal1", "signal2"],
    "tech_stack": ["tool1", "tool2"],
    "score": {company.get('score', 50)},
    "source_url": "primary source URL",
    "linkedin_url": "company LinkedIn URL if found",
    "founded_year": year_or_null,
    "headquarters": "city, state/country"
}}

Return ONLY valid JSON."""

            try:
                response_text = await self.call_gemini(enrich_prompt)

                json_str = response_text.strip()
                if "```json" in json_str:
                    json_str = json_str.split("```json")[1].split("```")[0]
                elif "```" in json_str:
                    json_str = json_str.split("```")[1].split("```")[0]

                enriched = json.loads(json_str.strip())
                enriched_companies.append(enriched)

            except Exception as e:
                logger.warning(
                    f"Failed to enrich {company_name}: {e}"
                )
                # Use existing data as fallback
                enriched_companies.append({
                    "name": company_name,
                    "industry": company.get("industry", ""),
                    "employee_count": company.get("estimated_employees"),
                    "estimated_revenue": "",
                    "website": "",
                    "description": company.get("description", ""),
                    "growth_signals": company.get("match_reasons", []),
                    "tech_stack": [],
                    "score": company.get("score", 50),
                    "source_url": company.get("source_url", "")
                })

        await memory.set("enriched_companies", enriched_companies)

        await self.emit(
            event_bus, "completed",
            f"Enriched {len(enriched_companies)} company profiles"
        )

        return {
            "enriched_count": len(enriched_companies),
            "companies": enriched_companies,
            "message": (
                f"Successfully enriched {len(enriched_companies)} "
                f"company profiles"
            )
        }
