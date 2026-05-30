from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, List
from langgraph.checkpoint.sqlite import SqliteSaver

from nodes.intent_classifier import classify_intent
from nodes.web_search import web_search
from nodes.reasoning import reason_and_answer
from nodes.human_loop import needs_human_input, ask_human_clarification
from nodes.memory_nodes import memory_load_node, memory_save_node

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage



import sqlite3



class AgentState(TypedDict, total=False):
    user_id: str
    messages: List[BaseMessage]


    intent: Optional[str]
    tool: Optional[str]
    web_results: Optional[str]
    chat_history: Optional[str]
    response: Optional[str]

    stop_flow: Optional[bool]   




def inject_prompt_factory(system_prompt: str):
    def inject_prompt(state: AgentState):
        state["system_prompt"] = system_prompt
        state["stop_flow"] = False   
        return state
    return inject_prompt


def intent_processing_node(state: AgentState):
    user_message = state["messages"][-1].content
    state["intent"] = classify_intent(user_message)
    print("Intent detected:", state["intent"])
    return state


def human_check_processing_node(state: AgentState):
    intent = state.get("intent")

    if intent and needs_human_input(intent):
        clarification = ask_human_clarification()

        state["messages"].append(AIMessage(content=clarification))
        state["stop_flow"] = True

    return state



def should_continue_after_human(state: AgentState):
    return not state.get("stop_flow", False)


def should_use_web(llm, user_input: str) -> bool:
    decision_prompt = f"""
You are deciding whether a user question requires up-to-date or external information.

If the question depends on:
- Recent events
- Current facts
- Latest products
- Prices
- News
- Time-sensitive information

Answer ONLY "yes" or "no".

Question:
{user_input}
"""
    response = llm.invoke(decision_prompt).content.strip().lower()
    return response.startswith("yes")


def router_processing_node(state: AgentState, llm):
    user_input = state["messages"][-1].content


    if should_use_web(llm, user_input):
        state["tool"] = "web_search"
    else:
        state["tool"] = "llm"

    print("Tool selected:", state["tool"])
    return state


def web_processing_node(state: AgentState):
    if state.get("tool") == "web_search":
        query = state["messages"][-1].content
        state["web_results"] = web_search(query)
    else:
        state["web_results"] = ""
    return state


from langchain_core.messages import AIMessage

def reasoning_processing_node(state: AgentState, llm):
    user_input = state["messages"][-1].content
    state["response"] = reason_and_answer(llm=llm, state=state)

    # Append assistant message
    state["messages"].append(AIMessage(content=state["response"]))

    return state





def build_graph(llm, experiment_name: str):

    graph = StateGraph(AgentState)

    # System prompt selection
    if experiment_name == "baseline":
        system_prompt = (
            "Answer concisely. Be precise and to the point. "
            "No examples and no analogies."
        )
    else:
        system_prompt = (
            "Explain using a real-world analogy and a step-by-step explanation. "
            "Write in paragraph form."
        )

  
    graph.add_node("inject_prompt_node", inject_prompt_factory(system_prompt))
    graph.add_node("intent_node", intent_processing_node)
    graph.add_node("human_check_node", human_check_processing_node)
    graph.add_node("router_node", lambda s: router_processing_node(s, llm))
    graph.add_node("web_node", web_processing_node)
    graph.add_node("memory_load_node", memory_load_node)
    graph.add_node("reasoning_node", lambda s: reasoning_processing_node(s, llm))
    graph.add_node("memory_save_node", memory_save_node)

    graph.set_entry_point("inject_prompt_node")

  
    graph.add_edge("inject_prompt_node", "intent_node")
    graph.add_edge("intent_node", "human_check_node")

    
    graph.add_conditional_edges(
        "human_check_node",
        should_continue_after_human,
        {
            True: "router_node",
            False: END
        }
    )

    graph.add_edge("router_node", "web_node")
    graph.add_edge("web_node", "memory_load_node")
    graph.add_edge("memory_load_node", "reasoning_node")
    graph.add_edge("reasoning_node", "memory_save_node")
    graph.add_edge("memory_save_node", END)

  
    conn = sqlite3.connect(
        "memory_store/graph_checkpoints.db",
        check_same_thread=False
    )
    checkpointer = SqliteSaver(conn)

    return graph.compile(checkpointer=checkpointer)




from langchain_groq import ChatGroq
from dotenv import load_dotenv


def studio_graph():
    load_dotenv()

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.7
    )

    return build_graph(llm, experiment_name="baseline")

