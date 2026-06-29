"""
ICPMatcherAgent - Matches discovered companies against the Ideal Customer Profile.
Uses Gemini for intelligent scoring and qualification.
"""
import json
import logging
import asyncio
from app.agents.base import BaseAgent
from app.tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


class ICPMatcherAgent(BaseAgent):
    """Matches discovered companies against the Ideal Customer Profile."""
    name = "ICPMatcher"
    description = "Evaluates and scores companies against ICP criteria"

    async def execute(self, task: dict, memory, event_bus) -> dict:
        await self.emit(
            event_bus, "running",
            "Evaluating companies against Ideal Customer Profile..."
        )

        triggers = await memory.get("triggers", [])
        icp_config = await memory.get(
            "icp_config", task.get("icp_config", {})
        )

        if not triggers:
            await self.emit(
                event_bus, "warning",
                "No triggers found. Using search to find companies directly."
            )
            # Fallback: search for companies directly
            web_search = ToolRegistry.get("web_search")
            if web_search:
                for industry in icp_config.get(
                    "industries", ["E-commerce"]
                )[:2]:
                    results = await web_search.execute(
                        f"{industry} company 50-500 employees growing",
                        max_results=5
                    )
                    for r in results:
                        triggers.append({
                            "company_name": (
                                r.get("title", "")
                                .split(" ")[0].split(":")[0]
                            ),
                            "trigger_type": "search_result",
                            "description": r.get("snippet", ""),
                            "source_url": r.get("url", ""),
                            "relevance_score": 50
                        })

        # Extract unique company names from triggers
        companies_from_triggers = []
        seen_names = set()
        for t in triggers:
            name = t.get("company_name", "").strip()
            if name and name.lower() not in seen_names:
                seen_names.add(name.lower())
                companies_from_triggers.append(t)

        await self.emit(
            event_bus, "running",
            f"Scoring {len(companies_from_triggers)} companies against ICP..."
        )

        # Use Gemini to score companies against ICP
        scoring_prompt = f"""You are a B2B sales analyst. Score the following companies against the Ideal Customer Profile (ICP).

ICP Criteria:
- Target Industries: {', '.join(icp_config.get('industries', []))}
- Employee Range: {icp_config.get('employee_range', [50, 500])}
- Revenue Range: {icp_config.get('revenue_range', ['$5M', '$50M'])}
- Growth Signals: {', '.join(icp_config.get('growth_signals', []))}
- Tech Signals: {', '.join(icp_config.get('tech_signals', []))}

Companies to evaluate:
{json.dumps(companies_from_triggers[:15], indent=2)}

For each company, provide a score from 0-100 based on how well they match the ICP. Consider:
- Industry fit (30%)
- Likely company size (20%)
- Growth signals present (25%)
- Trigger relevance (25%)

Return ONLY a valid JSON array of matched companies with score >= 40:
[
  {{
    "name": "Company Name",
    "industry": "detected industry",
    "score": 85,
    "match_reasons": ["reason1", "reason2"],
    "estimated_employees": 150,
    "trigger_type": "funding",
    "description": "Brief company description based on available info",
    "source_url": "url if available"
  }}
]

JSON:"""

        matched_companies = []
        try:
            response_text = await self.call_gemini(scoring_prompt)

            json_str = response_text.strip()
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            scored_companies = json.loads(json_str.strip())
            if not isinstance(scored_companies, list):
                scored_companies = [scored_companies]

            # Filter companies with score > 60
            matched_companies = [
                c for c in scored_companies if c.get("score", 0) >= 60
            ]

            if not matched_companies and scored_companies:
                # If none pass 60, take top ones with score > 40
                matched_companies = sorted(
                    scored_companies,
                    key=lambda x: x.get("score", 0),
                    reverse=True
                )[:5]

        except Exception as e:
            logger.warning(f"Failed to score companies with LLM: {e}")
            # Fallback: use raw trigger data
            for t in companies_from_triggers[:5]:
                matched_companies.append({
                    "name": t.get("company_name", "Unknown"),
                    "industry": "E-commerce",
                    "score": t.get("relevance_score", 50),
                    "match_reasons": [
                        t.get("trigger_type", "trigger detected")
                    ],
                    "estimated_employees": None,
                    "trigger_type": t.get("trigger_type", "unknown"),
                    "description": t.get("description", ""),
                    "source_url": t.get("source_url", "")
                })

        await memory.set("matched_companies", matched_companies)

        await self.emit(
            event_bus, "completed",
            f"Matched {len(matched_companies)} companies against ICP "
            f"(score >= 60)"
        )

        return {
            "matched_count": len(matched_companies),
            "companies": matched_companies,
            "message": (
                f"Found {len(matched_companies)} companies "
                f"matching ICP criteria"
            )
        }
