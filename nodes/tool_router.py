def route_tool(intent: str) -> str:
    """
    Decide which tool to use based on intent.

    Returns:
    - "web_search" → use Tavily
    - "llm" → use LLM directly
    """

    if intent == "needs_web_search":
        return "web_search"

    return "llm"

