"""
Configuration module for AgentFlow AI.
Loads environment variables and provides default configs.
"""
import os
from dotenv import load_dotenv

# Load .env from project root
_env_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
load_dotenv(_env_path)

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")
HUNTER_API_KEY = os.getenv("HUNTER_API_KEY", "")

# Default ICP Configuration
DEFAULT_ICP_CONFIG = {
    "industries": ["E-commerce", "D2C", "Retail Tech", "Online Marketplace"],
    "employee_range": [50, 500],
    "revenue_range": ["$5M", "$50M"],
    "growth_signals": [
        "recently raised funding",
        "expanding support teams",
        "launching new products"
    ],
    "tech_signals": ["Shopify", "Zendesk", "Intercom", "Freshdesk"]
}

# Default Persona Configuration
DEFAULT_PERSONA_CONFIG = [
    {
        "role": "Champion",
        "titles": [
            "Head of Customer Support",
            "Director of CX",
            "Customer Success Manager"
        ]
    },
    {
        "role": "Decision Maker",
        "titles": [
            "VP of Operations",
            "COO",
            "CEO",
            "Founder"
        ]
    },
    {
        "role": "Influencer",
        "titles": [
            "Head of Engineering",
            "CTO",
            "VP of Product"
        ]
    }
]


def get_gemini_model():
    """Return a configured Google Gemini GenerativeModel."""
    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    return genai.GenerativeModel("gemini-2.0-flash")


def get_groq_client():
    """Return a configured Groq client."""
    from groq import Groq
    return Groq(api_key=GROQ_API_KEY)
