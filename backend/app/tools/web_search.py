"""
WebSearchTool - Search the web using DuckDuckGo.
"""
from duckduckgo_search import DDGS
import asyncio
import logging

logger = logging.getLogger(__name__)


class WebSearchTool:
    """Search the web using DuckDuckGo."""
    name = "web_search"
    description = "Search the web using DuckDuckGo for real-time information"

    async def execute(self, query: str, max_results: int = 5) -> list[dict]:
        """Execute a web search query."""
        try:
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(None, self._search, query, max_results)
            return results
        except Exception as e:
            logger.error(f"Web search failed for '{query}': {e}")
            return []

    def _search(self, query: str, max_results: int) -> list[dict]:
        """Synchronous search wrapper."""
        try:
            # Create and set a new event loop for this thread to avoid loop errors
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
                return [
                    {
                        "title": r["title"],
                        "url": r["href"],
                        "snippet": r["body"]
                    }
                    for r in results
                ]
        except Exception as e:
            logger.error(f"DuckDuckGo search error: {e}")
            return []
