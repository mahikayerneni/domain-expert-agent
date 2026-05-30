from nodes.memory import load_recent_chats, save_chat


def memory_load_node(state: dict):
    """
    Load recent chat history for a user.
    Works safely for both normal runs and eval runs.
    """
    user_id = state.get("user_id", "eval_user")

    state["chat_history"] = load_recent_chats(user_id)
    return state


def memory_save_node(state: dict):
    """
    Save the latest interaction.
    Skips saving if required fields are missing (common in evals).
    """
    user_id = state.get("user_id", "eval_user")
    user_input = state.get("user_input")
    response = state.get("response")

    
    if user_input and response:
        save_chat(user_id, user_input, response)

    return state
