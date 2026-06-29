"""
NewsSearchTool - Search for business news using NewsAPI.
Falls back to mock data when API key is not configured.
"""
import httpx
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class NewsSearchTool:
    """Search for business news using NewsAPI."""
    name = "news_search"
    description = "Search for recent business news and press releases"

    async def execute(self, query: str, max_results: int = 5) -> list[dict]:
        """Execute a news search query."""
        from app.config import NEWSAPI_KEY

        if not NEWSAPI_KEY:
            logger.warning("NEWSAPI_KEY not set, returning mock news data")
            return self._mock_results(query, max_results)

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(
                    "https://newsapi.org/v2/everything",
                    params={
                        "q": query,
                        "sortBy": "publishedAt",
                        "pageSize": max_results,
                        "apiKey": NEWSAPI_KEY,
                        "language": "en"
                    }
                )
                response.raise_for_status()
                data = response.json()

                articles = data.get("articles", [])
                return [
                    {
                        "title": a.get("title", ""),
                        "url": a.get("url", ""),
                        "snippet": a.get("description", ""),
                        "published_at": a.get("publishedAt", ""),
                        "source": a.get("source", {}).get("name", "")
                    }
                    for a in articles
                ]
        except Exception as e:
            logger.error(f"News search failed for '{query}': {e}")
            return self._mock_results(query, max_results)

    def _mock_results(self, query: str, max_results: int) -> list[dict]:
        """Return mock news results when API is unavailable."""
        mock_news = [
            {
                "title": "E-commerce Startup Raises $25M Series B to Expand Customer Support AI",
                "url": "https://example.com/news/1",
                "snippet": (
                    "A fast-growing e-commerce company has secured $25M in Series B "
                    "funding to scale its AI-powered customer support operations, "
                    f"signaling strong demand in the {query} space."
                ),
                "published_at": (datetime.now() - timedelta(days=2)).isoformat(),
                "source": "TechCrunch"
            },
            {
                "title": "D2C Brands Investing Heavily in Customer Experience Technology",
                "url": "https://example.com/news/2",
                "snippet": (
                    "Direct-to-consumer brands are increasingly investing in CX "
                    "technology stacks, with spending up 40% year-over-year "
                    "according to a new industry report."
                ),
                "published_at": (datetime.now() - timedelta(days=5)).isoformat(),
                "source": "Forbes"
            },
            {
                "title": "Online Marketplace Platform Expands Support Team by 200%",
                "url": "https://example.com/news/3",
                "snippet": (
                    "A leading online marketplace has tripled its customer support "
                    "team amid rapid growth, highlighting the need for scalable "
                    "support solutions."
                ),
                "published_at": (datetime.now() - timedelta(days=7)).isoformat(),
                "source": "Business Insider"
            },
            {
                "title": "Retail Tech Company Launches AI Chatbot for E-commerce Support",
                "url": "https://example.com/news/4",
                "snippet": (
                    "A retail technology startup has launched an AI-powered chatbot "
                    "designed to handle customer inquiries for e-commerce businesses."
                ),
                "published_at": (datetime.now() - timedelta(days=10)).isoformat(),
                "source": "VentureBeat"
            },
            {
                "title": "Shopify Merchants Seek Better Customer Support Solutions",
                "url": "https://example.com/news/5",
                "snippet": (
                    "Survey reveals 78% of Shopify merchants are actively looking "
                    "for improved customer support tools as order volumes increase."
                ),
                "published_at": (datetime.now() - timedelta(days=14)).isoformat(),
                "source": "Retail Dive"
            }
        ]
        return mock_news[:max_results]
