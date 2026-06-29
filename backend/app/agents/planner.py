"""
PlannerAgent - Plans the workflow execution based on the objective and configs.
Uses Gemini for deep reasoning about the execution plan.
"""
import json
import logging
from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class PlannerAgent(BaseAgent):
    """Plans the workflow execution based on the objective and configs."""
    name = "PlannerAgent"
    description = "Analyzes the objective and creates a structured execution plan"

    async def execute(self, task: dict, memory, event_bus) -> dict:
        await self.emit(
            event_bus, "running",
            "Analyzing objective and creating execution plan..."
        )

        objective = task.get("objective", "")
        icp_config = task.get("icp_config", {})
        persona_config = task.get("persona_config", [])
        trigger_keywords = task.get("trigger_keywords", [])

        prompt = f"""You are a B2B sales intelligence planner. Analyze the following objective and create a detailed execution plan.

Objective: {objective}

Ideal Customer Profile (ICP):
{json.dumps(icp_config, indent=2)}

Target Personas:
{json.dumps(persona_config, indent=2)}

Trigger Keywords: {', '.join(trigger_keywords) if trigger_keywords else 'funding, hiring, product launch, expansion'}

Create an execution plan with the following structure. Return ONLY valid JSON:
{{
    "plan_summary": "Brief summary of the plan",
    "target_industries": ["list of industries to target"],
    "search_queries": ["list of search queries to find prospects"],
    "trigger_searches": ["list of trigger event searches"],
    "qualification_criteria": ["list of criteria for qualifying leads"],
    "persona_search_queries": ["list of queries to find decision makers"],
    "steps": [
        {{
            "step": 1,
            "agent": "TriggerMonitor",
            "action": "Search for business triggers and events",
            "details": "Search for funding, hiring, product launches in target industries"
        }},
        {{
            "step": 2,
            "agent": "ICPMatcher",
            "action": "Match and score companies against ICP",
            "details": "Evaluate discovered companies against ICP criteria"
        }},
        {{
            "step": 3,
            "agent": "CompanyEnrichment",
            "action": "Enrich company profiles",
            "details": "Gather detailed company data including tech stack, revenue, employees"
        }},
        {{
            "step": 4,
            "agent": "ContactDiscovery",
            "action": "Find decision makers and contacts",
            "details": "Identify and find contact info for target personas at qualified companies"
        }},
        {{
            "step": 5,
            "agent": "Summarizer",
            "action": "Generate executive summary and recommendations",
            "details": "Compile all findings into actionable intelligence report"
        }}
    ]
}}"""

        try:
            response_text = await self.call_gemini(prompt)

            # Extract JSON from response
            json_str = response_text
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            plan = json.loads(json_str.strip())

        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"Failed to parse LLM plan, using default plan: {e}")
            plan = {
                "plan_summary": f"Execute B2B sales discovery for: {objective}",
                "target_industries": icp_config.get(
                    "industries", ["E-commerce", "D2C"]
                ),
                "search_queries": [
                    f"{ind} companies hiring customer support"
                    for ind in icp_config.get("industries", ["E-commerce"])
                ] + [
                    f"{ind} startup funding 2024 2025"
                    for ind in icp_config.get("industries", ["E-commerce"])
                ],
                "trigger_searches": [
                    "e-commerce startup funding 2024 2025",
                    "d2c brand series A B funding",
                    "online retail company hiring customer support",
                    "e-commerce product launch 2024 2025"
                ],
                "qualification_criteria": [
                    "Company size between 50-500 employees",
                    "Revenue between $5M-$50M",
                    "Shows growth signals",
                    "Uses compatible tech stack"
                ],
                "persona_search_queries": [
                    f"{title} at e-commerce company"
                    for p in persona_config
                    for title in (
                        p.get("titles", []) if isinstance(p, dict) else []
                    )
                ],
                "steps": [
                    {
                        "step": 1, "agent": "TriggerMonitor",
                        "action": "Search for business triggers",
                        "details": "Find funding, hiring, launches"
                    },
                    {
                        "step": 2, "agent": "ICPMatcher",
                        "action": "Match companies to ICP",
                        "details": "Score and qualify"
                    },
                    {
                        "step": 3, "agent": "CompanyEnrichment",
                        "action": "Enrich company data",
                        "details": "Get details"
                    },
                    {
                        "step": 4, "agent": "ContactDiscovery",
                        "action": "Find contacts",
                        "details": "Discover decision makers"
                    },
                    {
                        "step": 5, "agent": "Summarizer",
                        "action": "Generate summary",
                        "details": "Compile report"
                    }
                ]
            }

        await memory.set("execution_plan", plan)
        await memory.set("objective", objective)
        await memory.set("icp_config", icp_config)
        await memory.set("persona_config", persona_config)
        await memory.set("trigger_keywords", trigger_keywords)

        await self.emit(
            event_bus, "completed",
            f"Execution plan created with {len(plan.get('steps', []))} steps"
        )

        return {
            "plan": plan,
            "message": (
                f"Created execution plan: "
                f"{plan.get('plan_summary', 'Plan ready')}"
            )
        }
