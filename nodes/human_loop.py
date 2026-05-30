def needs_human_input(intent: str) -> bool:
    """
    Decide whether we need clarification from the user.
    """

    if intent == "opinion":
        return True

    return False


def ask_human_clarification() -> str:
    """
    Ask the user to clarify their request.
    """

    return "Could you please clarify what exactly you are looking for?"
