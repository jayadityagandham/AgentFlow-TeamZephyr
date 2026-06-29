"""
ToolRegistry - Central registry for all available tools.
Auto-registers all built-in tools on import.
"""
import logging

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Central registry for all available tools."""
    _tools = {}

    @classmethod
    def register(cls, tool):
        """Register a tool instance."""
        cls._tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")

    @classmethod
    def get(cls, name: str):
        """Get a tool by name."""
        return cls._tools.get(name)

    @classmethod
    def list_tools(cls) -> dict:
        """List all registered tools with their descriptions."""
        return {name: tool.description for name, tool in cls._tools.items()}

    @classmethod
    def register_all(cls):
        """Register all built-in tools."""
        from app.tools.web_search import WebSearchTool
        from app.tools.news_search import NewsSearchTool
        from app.tools.email_finder import EmailFinderTool

        cls.register(WebSearchTool())
        cls.register(NewsSearchTool())
        cls.register(EmailFinderTool())

        logger.info(f"All tools registered: {list(cls._tools.keys())}")
