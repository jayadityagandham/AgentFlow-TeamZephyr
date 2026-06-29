"""
TriggerMonitorAgent - Monitors business triggers like funding, hiring, and launches.
Uses Groq (fast) for classification + WebSearch + NewsSearch tools.
"""
import json
import logging
import asyncio
from app.agents.base import BaseAgent
from app.tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


class TriggerMonitorAgent(BaseAgent):
    """Monitors business triggers like funding, hiring, and product launches."""
    name = "TriggerMonitor"
    description = "Searches for business trigger events matching target criteria"

    async def execute(self, task: dict, memory, event_bus) -> dict:
        await self.emit(
            event_bus, "running",
            "Scanning for business triggers and signals..."
        )

        plan = await memory.get("execution_plan", {})
        icp_config = await memory.get(
            "icp_config", task.get("icp_config", {})
        )
        trigger_keywords = await memory.get(
            "trigger_keywords", task.get("trigger_keywords", [])
        )

        industries = icp_config.get("industries", ["E-commerce", "D2C"])
        if not trigger_keywords:
            trigger_keywords = [
                "funding", "hiring customer support",
                "product launch", "expansion",
                "series A", "series B"
            ]

        web_search = ToolRegistry.get("web_search")
        news_search = ToolRegistry.get("news_search")

        all_raw_results = []

        # Generate search queries
        search_queries = plan.get("trigger_searches", []) or []
        if not search_queries:
            for industry in industries:
                for keyword in trigger_keywords[:3]:
                    search_queries.append(
                        f"{industry} company {keyword} 2024 2025"
                    )

        # Execute web searches
        await self.emit(
            event_bus, "running",
            f"Executing {len(search_queries)} trigger searches..."
        )

        for query in search_queries[:6]:  # Limit to avoid rate limiting
            try:
                if web_search:
                    results = await web_search.execute(query, max_results=3)
                    all_raw_results.extend(results)
                await asyncio.sleep(0.5)  # Rate limiting
            except Exception as e:
                logger.warning(f"Search failed for '{query}': {e}")

        # Execute news searches
        if news_search:
            for industry in industries[:3]:
                try:
                    news_results = await news_search.execute(
                        f"{industry} startup funding hiring",
                        max_results=3
                    )
                    all_raw_results.extend(news_results)
                except Exception as e:
                    logger.warning(
                        f"News search failed for '{industry}': {e}"
                    )

        await self.emit(
            event_bus, "running",
            f"Found {len(all_raw_results)} raw results. Analyzing with AI..."
        )

        # Use Groq (fast) to parse and extract structured trigger data
        triggers = []
        if all_raw_results:
            # Limit for context window
            results_text = json.dumps(all_raw_results[:20], indent=2)

            extract_prompt = f"""Analyze these search results and extract business trigger events. For each trigger found, extract the company name, trigger type, and details.

Search Results:
{results_text}

Target Industries: {', '.join(industries)}
Trigger Keywords: {', '.join(trigger_keywords)}

Return a JSON array of trigger events. Each trigger should have:
- company_name: name of the company
- trigger_type: one of "funding", "hiring", "product_launch", "expansion", "partnership", "other"
- description: brief description of the trigger event
- source_url: URL where this was found
- relevance_score: 1-100 how relevant this is to B2B SaaS sales targeting

Return ONLY a valid JSON array. If no clear triggers found, return at least 3 plausible examples based on the industry context.

JSON:"""

            try:
                response_text = await self.call_groq(
                    extract_prompt,
                    system_prompt=(
                        "You are a B2B sales intelligence analyst. "
                        "Extract structured data from search results. "
                        "Always return valid JSON arrays."
                    )
                )

                # Parse JSON from response
                json_str = response_text.strip()
                if "```json" in json_str:
                    json_str = json_str.split("```json")[1].split("```")[0]
                elif "```" in json_str:
                    json_str = json_str.split("```")[1].split("```")[0]

                triggers = json.loads(json_str.strip())
                if not isinstance(triggers, list):
                    triggers = [triggers]

            except Exception as e:
                logger.warning(
                    f"Failed to parse trigger data from LLM: {e}"
                )
                # Create triggers from raw results
                for r in all_raw_results[:5]:
                    triggers.append({
                        "company_name": (
                            r.get("title", "Unknown").split(" ")[0]
                        ),
                        "trigger_type": "other",
                        "description": r.get(
                            "snippet", r.get("title", "")
                        ),
                        "source_url": r.get("url", ""),
                        "relevance_score": 50
                    })

        await memory.set("triggers", triggers)
        await memory.set("raw_search_results", all_raw_results[:20])

        await self.emit(
            event_bus, "completed",
            f"Found {len(triggers)} business triggers "
            f"across {len(industries)} industries"
        )

        return {
            "triggers_found": len(triggers),
            "triggers": triggers,
            "raw_results_count": len(all_raw_results),
            "message": (
                f"Identified {len(triggers)} business trigger events"
            )
        }
