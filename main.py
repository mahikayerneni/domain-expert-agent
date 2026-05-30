from langchain_groq import ChatGroq
from graph import build_graph
from nodes.memory import init_chat_db
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

def run_chatbot():
    print("Starting Domain Expert Agent\n")

    user_id = "demo_user_1"
    init_chat_db()

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.7,
    )

    graph = build_graph(llm, experiment_name="baseline")

    print("Agent ready (type 'exit' to quit)\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("Agent: Goodbye")
            break

        result = graph.invoke(
            {
                "user_id": user_id,
                "messages": [HumanMessage(content=user_input)]
            },
            config={
                "configurable": {
                    "thread_id": user_id
                }
            }
        )

        print("\nAgent:", result["messages"][-1].content, "\n")


if __name__ == "__main__":
    run_chatbot()
