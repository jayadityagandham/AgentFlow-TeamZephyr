"""
SummarizerAgent - Generates executive summary and recommendations.
Uses Gemini to compile all findings into an actionable intelligence report.
"""
import json
import logging
from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class SummarizerAgent(BaseAgent):
    """Generates executive summary and recommendations from all data."""
    name = "Summarizer"
    description = "Compiles all findings into an actionable intelligence report"

    async def execute(self, task: dict, memory, event_bus) -> dict:
        await self.emit(
            event_bus, "running",
            "Generating executive summary and recommendations..."
        )

        objective = await memory.get("objective", "")
        triggers = await memory.get("triggers", [])
        matched_companies = await memory.get("matched_companies", [])
        enriched_companies = await memory.get("enriched_companies", [])
        contacts = await memory.get("contacts", [])
        plan = await memory.get("execution_plan", {})

        summary_prompt = f"""You are a senior B2B sales strategist. Create a comprehensive executive summary based on the following customer discovery data.

Objective: {objective}

Execution Plan Summary: {plan.get('plan_summary', 'N/A')}

Business Triggers Found: {len(triggers)}
Trigger Details:
{json.dumps(triggers[:10], indent=2)}

Matched Companies (ICP Score >= 60): {len(matched_companies)}
Company Details:
{json.dumps(enriched_companies[:10], indent=2)}

Contacts Discovered: {len(contacts)}
Contact Details:
{json.dumps(contacts[:15], indent=2)}

Generate a comprehensive report as JSON:
{{
    "executive_summary": "3-4 paragraph executive summary of findings",
    "key_findings": [
        "Key finding 1",
        "Key finding 2",
        "Key finding 3"
    ],
    "top_prospects": [
        {{
            "company": "Company Name",
            "score": 85,
            "reason": "Why this is a top prospect",
            "recommended_approach": "Suggested outreach strategy",
            "key_contacts": ["Contact Name - Title"]
        }}
    ],
    "outreach_strategies": [
        {{
            "strategy_name": "Strategy name",
            "target_persona": "Champion|Decision Maker|Influencer",
            "channel": "Email|LinkedIn|Phone",
            "message_theme": "Key message theme",
            "timing": "When to reach out"
        }}
    ],
    "market_insights": [
        "Insight about the market"
    ],
    "recommended_next_steps": [
        "Next step 1",
        "Next step 2"
    ],
    "total_companies_analyzed": {len(enriched_companies)},
    "total_contacts_found": {len(contacts)},
    "total_triggers_detected": {len(triggers)}
}}

Make the recommendations specific, actionable, and based on the actual data found. Return ONLY valid JSON."""

        try:
            response_text = await self.call_gemini(summary_prompt)

            json_str = response_text.strip()
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            summary = json.loads(json_str.strip())

        except Exception as e:
            logger.warning(f"Failed to generate summary with LLM: {e}")
            # Fallback summary
            top_companies = sorted(
                enriched_companies,
                key=lambda x: x.get("score", 0),
                reverse=True
            )[:5]
            summary = {
                "executive_summary": (
                    f"Customer discovery workflow completed for objective: "
                    f"{objective}. Analyzed {len(enriched_companies)} "
                    f"companies and discovered {len(contacts)} contacts "
                    f"across {len(triggers)} business trigger events. "
                    f"The top prospects have been identified and ranked "
                    f"by ICP fit score."
                ),
                "key_findings": [
                    (
                        f"Identified {len(triggers)} business trigger "
                        f"events in target industries"
                    ),
                    (
                        f"{len(matched_companies)} companies matched the "
                        f"Ideal Customer Profile criteria"
                    ),
                    (
                        f"Discovered {len(contacts)} decision-makers "
                        f"across target companies"
                    )
                ],
                "top_prospects": [
                    {
                        "company": c.get("name", "Unknown"),
                        "score": c.get("score", 0),
                        "reason": (
                            f"Strong ICP match in "
                            f"{c.get('industry', 'target industry')}"
                        ),
                        "recommended_approach": (
                            "Multi-touch outreach via LinkedIn and email"
                        ),
                        "key_contacts": [
                            f"{ct.get('name', 'N/A')} - "
                            f"{ct.get('title', 'N/A')}"
                            for ct in contacts
                            if ct.get('company', '').lower()
                            == c.get('name', '').lower()
                        ][:2]
                    }
                    for c in top_companies
                ],
                "outreach_strategies": [
                    {
                        "strategy_name": "LinkedIn Warm Outreach",
                        "target_persona": "Champion",
                        "channel": "LinkedIn",
                        "message_theme": (
                            "Congratulate on trigger event, "
                            "introduce solution"
                        ),
                        "timing": (
                            "Within 1-2 weeks of trigger event"
                        )
                    }
                ],
                "market_insights": [
                    "Target market shows active growth signals"
                ],
                "recommended_next_steps": [
                    "Prioritize outreach to top 5 prospects",
                    "Personalize messaging based on trigger events",
                    "Schedule discovery calls with champions first"
                ],
                "total_companies_analyzed": len(enriched_companies),
                "total_contacts_found": len(contacts),
                "total_triggers_detected": len(triggers)
            }

        await memory.set("summary", summary)

        await self.emit(
            event_bus, "completed",
            f"Executive summary generated. "
            f"Top {len(summary.get('top_prospects', []))} "
            f"prospects identified."
        )

        return {
            "summary": summary,
            "message": (
                f"Generated executive summary with "
                f"{len(summary.get('top_prospects', []))} "
                f"top prospect recommendations"
            )
        }
