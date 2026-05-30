from tavily import TavilyClient
import os
from dotenv import load_dotenv


load_dotenv()


tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def web_search(query: str) -> str:
    """
    Performs a web search using Tavily and returns a text summary.
    """
    try:
        results = tavily.search(
            query=query,
            max_results=5
        )

        summaries = []

        for item in results.get("results", []):
            title = item.get("title", "")
            content = item.get("content", "")
            summaries.append(f"- {title}: {content}")

        return "\n".join(summaries)

    except Exception as e:
        return f"Web search failed: {str(e)}"
