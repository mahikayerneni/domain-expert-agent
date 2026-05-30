from langchain_core.messages import SystemMessage, HumanMessage


def reason_and_answer(llm, state):
    system_prompt = state.get(
        "system_prompt",
        "You are a helpful domain expert."
    )

    user_input = state.get("user_input", "")
    web_results = state.get("web_results", "")
    chat_history = state.get("chat_history", "")

    context = web_results if web_results else ""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=f"""
Previous conversation:
{chat_history}

User question:
{user_input}

Additional context (if any):
{context}

Use the previous conversation to interpret follow-up questions.
If additional context is provided, prioritize it over prior knowledge.
"""
        )
    ]

    response = llm.invoke(messages)
    return response.content




