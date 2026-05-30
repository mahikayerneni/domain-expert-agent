
from graph import build_graph
from langchain_groq import ChatGroq


def graph():
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.7
    )

    return build_graph(llm, experiment_name="baseline")

