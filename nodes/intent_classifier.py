def classify_intent(user_input: str) -> str:
    """
    Classify the user's intent based on keywords.
    Returns one of:
     informational
     comparison
     needs_web_search
     opinion
    """

    text = user_input.lower()

   
    if any(word in text for word in ["compare", "difference", "vs", "versus", "better"]):
        return "comparison"

    # Web search 
    if any(word in text for word in [
        "latest", "current", "recent", "news",
        "today", "trends", "2024", "2025"
    ]):
        return "needs_web_search"

    
    if any(word in text for word in ["should i", "is it good", "is it worth", "recommend"]):
        return "opinion"

        
  



    # Default case
    return "informational"
