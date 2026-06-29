"""
OutreachAgent - Generates personalized outreach emails after Human-in-the-Loop approval.
Uses the verified prospects, contacts, and business triggers to draft context-aware messages.
"""
import json
import logging
from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class OutreachAgent(BaseAgent):
    """Generates highly personalized outreach emails for verified prospects."""
    name = "OutreachAgent"
    description = "Drafts personalized outreach emails based on research data and HITL approval"

    async def execute(self, task: dict, memory, event_bus) -> dict:
        await self.emit(
            event_bus, "running",
            "Executing Outreach Campaign: Generating personalized emails..."
        )

        objective = await memory.get("objective", "")
        summary = await memory.get("summary", {})
        contacts = await memory.get("contacts", [])
        enriched_companies = await memory.get("enriched_companies", [])
        
        # Only target top prospects identified in the summary
        top_prospects = summary.get("top_prospects", [])
        if not top_prospects:
            top_prospects = [
                {"company": c.get("name"), "key_contacts": []}
                for c in enriched_companies[:3]
            ]
            
        generated_emails = []

        for prospect in top_prospects:
            company_name = prospect.get("company", "Unknown")
            reason = prospect.get("reason", "high growth signals")
            
            # Find the company details
            company_details = next((c for c in enriched_companies if c.get("name", "").lower() == company_name.lower()), {})
            
            # Find the contacts for this company
            company_contacts = [c for c in contacts if c.get("company", "").lower() == company_name.lower()]
            
            if not company_contacts:
                continue
                
            for contact in company_contacts[:2]:  # Top 2 contacts per company
                contact_name = contact.get("name", "there")
                contact_title = contact.get("title", "Leader")
                
                prompt = f"""You are an elite B2B Sales Executive reaching out to a prospect.
Write a highly personalized, concise, and compelling cold email.

My Goal: {objective}

Prospect Details:
Name: {contact_name}
Title: {contact_title}
Company: {company_name}
Why we are reaching out (Trigger/Reason): {reason}
Company context: {company_details.get('description', '')}

Requirements:
- Keep it under 120 words.
- Subject line must be catchy and relevant.
- Start directly with the trigger or context (don't say "I hope you are well").
- Pitch the value proposition naturally based on their context.
- End with a soft, low-friction call to action.

Return ONLY a valid JSON object with the following structure:
{{
    "subject": "The email subject line",
    "body": "The full email body text",
    "recipient_name": "{contact_name}",
    "recipient_email": "{contact.get('email', 'unknown@domain.com')}",
    "company": "{company_name}"
}}"""

                try:
                    response_text = await self.call_gemini(prompt)
                    
                    json_str = response_text.strip()
                    if "```json" in json_str:
                        json_str = json_str.split("```json")[1].split("```")[0]
                    elif "```" in json_str:
                        json_str = json_str.split("```")[1].split("```")[0]

                    email_data = json.loads(json_str.strip())
                    generated_emails.append(email_data)
                    
                    await self.emit(
                        event_bus, "running",
                        f"Drafted email for {contact_name} at {company_name}"
                    )
                except Exception as e:
                    logger.warning(f"Failed to generate email for {contact_name}: {e}")
                    # Fallback email
                    generated_emails.append({
                        "subject": f"Quick question about {company_name}'s growth",
                        "body": f"Hi {contact_name},\n\nNoticed {company_name}'s recent growth signals and wanted to reach out. We help companies like yours scale effectively.\n\nOpen to a quick chat next week?\n\nBest,\nSales Team",
                        "recipient_name": contact_name,
                        "recipient_email": contact.get('email', f'{contact_name.lower().replace(" ", ".")}@{company_name.lower().replace(" ", "")}.com'),
                        "company": company_name
                    })

        await memory.set("generated_emails", generated_emails)
        
        await self.emit(
            event_bus, "completed",
            f"Outreach execution complete. Generated {len(generated_emails)} personalized emails."
        )

        return {
            "emails_generated": len(generated_emails),
            "campaign_status": "drafted"
        }
