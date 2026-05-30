from nodes.memory import load_recent_chats, save_chat
from langchain_core.messages import HumanMessage

MAX_TURNS = 10


def summarize_if_needed(state: dict):
    """
    Summarize conversation if it becomes too long (per user).
    """

    user_id = state["user_id"]  

    history = load_recent_chats(user_id, limit=MAX_TURNS + 1)

    if not history:
        return state

    if history.count("User:") <= MAX_TURNS:
        return state

    llm = state.get("llm")
    if not llm:
        return state

    summary_prompt = f"""
Summarize the following conversation briefly,
keeping only important context and user preferences:

{history}
"""

    summary = llm.invoke([HumanMessage(content=summary_prompt)]).content

   
    save_chat(user_id, "[Conversation Summary]", summary)

    return state
