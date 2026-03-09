"""
Web Search Tool — searches the web using Tavily API.
Falls back to a mock response if TAVILY_API_KEY is not set (for testing).
"""

import os
import logging
from langchain.tools import BaseTool
from pydantic import Field

logger = logging.getLogger(__name__)


class WebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = (
        "Search the web for current information. "
        "Use this when you need up-to-date facts, news, or data. "
        "Input should be a clear search query string."
    )

    def _run(self, query: str) -> str:
        """Execute a web search and return results."""
        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            logger.warning("TAVILY_API_KEY not set — returning mock search result")
            return self._mock_search(query)

        try:
            from tavily import TavilyClient
            client = TavilyClient(api_key=api_key)
            response = client.search(
                query=query,
                search_depth="advanced",
                max_results=5,
                include_answer=True,
            )

            results = []
            if response.get("answer"):
                results.append(f"Summary: {response['answer']}\n")

            for i, r in enumerate(response.get("results", []), 1):
                results.append(
                    f"[{i}] {r.get('title', 'No title')}\n"
                    f"    URL: {r.get('url', '')}\n"
                    f"    {r.get('content', '')[:300]}...\n"
                )

            return "\n".join(results) if results else "No results found."

        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return f"Search error: {str(e)}"

    def _mock_search(self, query: str) -> str:
        return (
            f"[MOCK SEARCH RESULT for '{query}']\n"
            "This is a placeholder. Set TAVILY_API_KEY for real web search.\n"
            "Result 1: Example article about the topic...\n"
            "Result 2: Another relevant source..."
        )

    async def _arun(self, query: str) -> str:
        return self._run(query)
