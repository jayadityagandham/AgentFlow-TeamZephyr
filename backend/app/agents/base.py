"""
BaseAgent - Abstract base class for all agents in the pipeline.
Provides common utilities for LLM calls and event emission.
"""
from abc import ABC, abstractmethod
import datetime
import asyncio
import logging

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all agents in the pipeline."""
    name: str = "BaseAgent"
    description: str = "Base agent"

    def __init__(self):
        if not hasattr(self, 'name') or self.name == "BaseAgent":
            self.name = self.__class__.__name__

    @abstractmethod
    async def execute(self, task: dict, memory, event_bus) -> dict:
        """Execute the agent's task. Returns result dict."""
        pass

    async def emit(self, event_bus, status: str, message: str, data: dict = None):
        """Emit an event to the event bus."""
        event = {
            "agent": self.name,
            "status": status,
            "message": message,
            "data": data,
            "timestamp": datetime.datetime.now().isoformat()
        }
        if event_bus:
            await event_bus.put(event)
        logger.info(f"[{self.name}] {status}: {message}")
        return event

    async def call_gemini(self, prompt: str) -> str:
        """Call Gemini model with a prompt."""
        from app.config import get_gemini_model, GEMINI_API_KEY
        import os

        # Check if GEMINI_API_KEY is set and valid
        if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here" or "here" in GEMINI_API_KEY.lower():
            logger.warning(f"GEMINI_API_KEY is not set. Generating mock response for {self.name}...")
            return self._generate_mock_response(prompt)

        try:
            model = get_gemini_model()
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, model.generate_content, prompt
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini call failed: {e}. Generating mock fallback...")
            return self._generate_mock_response(prompt)

    async def call_groq(self, prompt: str, system_prompt: str = "") -> str:
        """Call Groq model with a prompt."""
        from app.config import get_groq_client, GROQ_API_KEY

        # Check if GROQ_API_KEY is set and valid
        if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here" or "here" in GROQ_API_KEY.lower():
            logger.warning(f"GROQ_API_KEY is not set. Generating mock response for {self.name}...")
            return self._generate_mock_response(prompt)

        try:
            client = get_groq_client()
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=messages,
                    temperature=0.3,
                    max_tokens=4096
                )
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq call failed: {e}. Generating mock fallback...")
            return self._generate_mock_response(prompt)

    def _generate_mock_response(self, prompt: str) -> str:
        """Generate a contextually accurate mock JSON response based on the agent name."""
        import json

        if self.name == "PlannerAgent":
            return json.dumps({
                "plan_summary": "Execute B2B sales discovery for SupportAI CRM targeting e-commerce companies.",
                "target_industries": ["E-commerce", "D2C", "Retail Tech"],
                "search_queries": [
                    "e-commerce company funding 2024",
                    "D2C brands hiring customer support",
                    "shopify store expansion news"
                ],
                "trigger_searches": [
                    "e-commerce startup funding 2024 2025",
                    "d2c brand series A B funding",
                    "online retail company hiring customer support"
                ],
                "qualification_criteria": [
                    "Company size between 50-500 employees",
                    "Revenue between $5M-$50M",
                    "Growth signals (funding or hiring)",
                    "Uses compatible tech stack (Shopify, Zendesk)"
                ],
                "persona_search_queries": [
                    "VP of Customer Support at e-commerce company",
                    "Director of CX at Shopify store",
                    "Head of Operations at D2C brand"
                ],
                "steps": [
                    { "step": 1, "agent": "TriggerMonitor", "action": "Search for business triggers", "details": "Find funding, hiring, launches" },
                    { "step": 2, "agent": "ICPMatcher", "action": "Match companies to ICP", "details": "Score and qualify" },
                    { "step": 3, "agent": "CompanyEnrichment", "action": "Enrich company data", "details": "Get details" },
                    { "step": 4, "agent": "ContactDiscovery", "action": "Find contacts", "details": "Discover decision makers" },
                    { "step": 5, "agent": "Summarizer", "action": "Generate summary", "details": "Compile report" }
                ]
            }, indent=2)

        elif self.name == "TriggerMonitor":
            return json.dumps([
                {
                    "company_name": "GlowWear",
                    "trigger_type": "funding",
                    "description": "GlowWear, a rapidly growing D2C activewear brand, raised $12M in Series A funding to expand its global footprint and scale operations.",
                    "source_url": "https://techcrunch.com/2025/02/10/glowwear-series-a-funding/",
                    "relevance_score": 95
                },
                {
                    "company_name": "ShopVibe",
                    "trigger_type": "hiring",
                    "description": "ShopVibe, an e-commerce platform for curated home decor, is actively hiring 15+ new customer service representatives and a Head of CX.",
                    "source_url": "https://www.linkedin.com/jobs/shopvibe-customer-service-head/",
                    "relevance_score": 90
                },
                {
                    "company_name": "FitTrend",
                    "trigger_type": "product_launch",
                    "description": "FitTrend launched a new personalized nutrition subscription model and is expanding its customer support hours to 24/7.",
                    "source_url": "https://www.retaildive.com/news/fittrend-subscription-launch/",
                    "relevance_score": 85
                },
                {
                    "company_name": "LuxeBox",
                    "trigger_type": "expansion",
                    "description": "LuxeBox is expanding its operations into Europe and establishing a new localized support team in London.",
                    "source_url": "https://www.prweb.com/releases/luxebox-european-expansion/",
                    "relevance_score": 80
                }
            ], indent=2)

        elif self.name == "ICPMatcher":
            return json.dumps([
                {
                    "company_name": "GlowWear",
                    "matched": True,
                    "score": 94,
                    "reasoning": "Fits e-commerce/D2C industry. Size (approx. 120 employees) and Series A funding ($12M) match revenue and growth signals perfectly. Actively expanding support operations."
                },
                {
                    "company_name": "ShopVibe",
                    "matched": true,
                    "score": 88,
                    "reasoning": "Fits curated retail tech industry. Headcount (approx. 85 employees) and active support hiring signals high demand for customer support CRM solutions."
                },
                {
                    "company_name": "FitTrend",
                    "matched": true,
                    "score": 82,
                    "reasoning": "Fits health e-commerce subscription model. Headcount (approx. 150 employees) and 24/7 support hours expansion match support automation tools."
                },
                {
                    "company_name": "LuxeBox",
                    "matched": false,
                    "score": 45,
                    "reasoning": "Fits retail luxury model but headcount (12 employees) is below target ICP range of 50-500. Revenue is estimated under $1.5M ARR."
                }
            ], indent=2)

        elif self.name == "CompanyEnrichment":
            target_company = "GlowWear"
            for c_name in ["GlowWear", "ShopVibe", "FitTrend", "LuxeBox"]:
                if c_name.lower() in prompt.lower():
                    target_company = c_name
                    break

            companies = [
                {
                    "name": "GlowWear",
                    "industry": "D2C Apparel & Fashion",
                    "employee_count": 120,
                    "estimated_revenue": "$15M ARR",
                    "website": "glowwear-style.com",
                    "description": "Premium athletic apparel brand utilizing eco-friendly materials and direct-to-consumer digital channels.",
                    "growth_signals": ["$12M Series A funding", "25% YoY headcount increase"],
                    "tech_stack": ["Shopify Plus", "Zendesk", "Klaviyo", "Google Analytics"],
                    "score": 94,
                    "source_url": "https://techcrunch.com/2025/02/10/glowwear-series-a-funding/"
                },
                {
                    "name": "ShopVibe",
                    "industry": "Home Decor & Furnishing",
                    "employee_count": 85,
                    "estimated_revenue": "$8M ARR",
                    "website": "shopvibe-home.com",
                    "description": "Curated online marketplace connecting independent designers with premium home buyers.",
                    "growth_signals": ["Hiring surge in CX division", "Recent office expansion"],
                    "tech_stack": ["Shopify Plus", "Intercom", "Gorgias", "Hotjar"],
                    "score": 88,
                    "source_url": "https://www.linkedin.com/jobs/shopvibe-customer-service-head/"
                },
                {
                    "name": "FitTrend",
                    "industry": "Health & Wellness Tech",
                    "employee_count": 150,
                    "estimated_revenue": "$22M ARR",
                    "website": "fittrend-nutrition.com",
                    "description": "Personalized health tracking and nutritional supplement subscription service.",
                    "growth_signals": ["New product line subscription launch", "Expanding to 24/7 support hours"],
                    "tech_stack": ["Shopify Plus", "Freshdesk", "Zendesk", "Recharge"],
                    "score": 82,
                    "source_url": "https://www.retaildive.com/news/fittrend-subscription-launch/"
                },
                {
                    "name": "LuxeBox",
                    "industry": "Luxury Subscription Retail",
                    "employee_count": 12,
                    "estimated_revenue": "$1.2M ARR",
                    "website": "luxebox-style.com",
                    "description": "Premium monthly fashion and styling subscription service for high-end consumers.",
                    "growth_signals": ["European expansion plans", "Localized office setup in London"],
                    "tech_stack": ["Shopify Plus", "Zendesk", "Klaviyo"],
                    "score": 45,
                    "source_url": "https://www.prweb.com/releases/luxebox-european-expansion/"
                }
            ]

            # Find the requested company
            for c in companies:
                if c["name"].lower() in target_company.lower():
                    return json.dumps(c, indent=2)

            return json.dumps(companies[0], indent=2)

        elif self.name == "ContactDiscovery":
            target_company = "GlowWear"
            for c_name in ["GlowWear", "ShopVibe", "FitTrend", "LuxeBox"]:
                if c_name.lower() in prompt.lower():
                    target_company = c_name
                    break

            all_contacts = [
                {
                    "name": "Sarah Jenkins",
                    "title": "Head of Customer Experience",
                    "company": "GlowWear",
                    "email": "sarah.jenkins@glowwear-style.com",
                    "phone": "+1 (555) 382-9102",
                    "linkedin_url": "linkedin.com/in/sarah-jenkins-glowwear",
                    "persona_role": "Champion"
                },
                {
                    "name": "Michael Chang",
                    "title": "Chief Operations Officer",
                    "company": "GlowWear",
                    "email": "m.chang@glowwear-style.com",
                    "phone": "+1 (555) 382-9100",
                    "linkedin_url": "linkedin.com/in/michael-chang-ops",
                    "persona_role": "Decision Maker"
                },
                {
                    "name": "David Miller",
                    "title": "Director of Customer Success",
                    "company": "ShopVibe",
                    "email": "david@shopvibe-home.com",
                    "phone": "+1 (555) 472-8319",
                    "linkedin_url": "linkedin.com/in/david-miller-cx",
                    "persona_role": "Champion"
                },
                {
                    "name": "Elena Rostova",
                    "title": "VP of Operations & Logistics",
                    "company": "ShopVibe",
                    "email": "elena.rostova@shopvibe-home.com",
                    "phone": "+1 (555) 472-8300",
                    "linkedin_url": "linkedin.com/in/elena-rostova-shopvibe",
                    "persona_role": "Decision Maker"
                },
                {
                    "name": "Jessica Albright",
                    "title": "Customer Support Director",
                    "company": "FitTrend",
                    "email": "jessica.albright@fittrend-nutrition.com",
                    "phone": "+1 (555) 912-7483",
                    "linkedin_url": "linkedin.com/in/jessica-albright-support",
                    "persona_role": "Champion"
                },
                {
                    "name": "Marcus Aurelius",
                    "title": "Chief Executive Officer",
                    "company": "FitTrend",
                    "email": "marcus@fittrend-nutrition.com",
                    "phone": "+1 (555) 912-7400",
                    "linkedin_url": "linkedin.com/in/marcus-aurelius-fittrend",
                    "persona_role": "Decision Maker"
                }
            ]

            # Filter contacts for target company
            company_contacts = [c for c in all_contacts if c["company"].lower() == target_company.lower()]
            return json.dumps(company_contacts, indent=2)

        elif self.name == "Summarizer":
            return json.dumps({
                "executive_summary": "SupportAI has identified 3 high-probability, qualified e-commerce companies (GlowWear, ShopVibe, FitTrend) matching the ICP. These companies are experiencing rapid growth (Series A funding, CX hiring surges, or new subscription launches) and show clear indicators for CRM support tooling replacement/upgrade.",
                "recommended_next_actions": [
                    "Reach out to Sarah Jenkins (Head of CX, GlowWear) highlighting how SupportAI can automate support requests and handle Series A growth scaling seamlessly.",
                    "Draft a COO-level email for Michael Chang (COO, GlowWear) highlighting cost efficiencies of SupportAI over Zendesk.",
                    "Schedule a call with David Miller (Director of CS, ShopVibe) referencing their active customer support hiring surge.",
                    "Send a localized support proposal to Elena Rostova (VP of Operations, ShopVibe) to streamline logistics-related queries.",
                    "Engage Jessica Albright (CS Director, FitTrend) with a case study on managing 24/7 subscription support with AI agents."
                ]
            }, indent=2)

        elif self.name == "OutreachAgent":
            import re
            name_match = re.search(r"Name: (.*)", prompt)
            company_match = re.search(r"Company: (.*)", prompt)
            contact_name = name_match.group(1).strip() if name_match else "Leader"
            company_name = company_match.group(1).strip() if company_match else "Company"
            
            return json.dumps({
                "subject": f"Quick question about {company_name}'s growth",
                "body": f"Hi {contact_name},\n\nNoticed {company_name}'s recent growth signals and wanted to reach out. We help companies like yours scale effectively.\n\nOpen to a quick chat next week?\n\nBest,\nSales Team",
                "recipient_name": contact_name,
                "recipient_email": f"{contact_name.lower().replace(' ', '.')}@{company_name.lower().replace(' ', '')}.com",
                "company": company_name
            }, indent=2)

        return "{}"

