import os
import json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from graph import build_graph



load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "domain_expert_tracing_eval"

EXPERIMENT_NAME = "baseline"  


def get_llm():
    return ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0
    )



def judge_answer(question: str, answer: str):
    judge_llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0
    )

    prompt = f"""
You are an expert evaluator of AI answers.
Be VERY strict.
If the answer shows uncertainty, vague claims, or unverified facts,
reduce correctness and increase hallucination risk.

Question:
{question}

Answer:
{answer}

Rate the answer from 0 to 5 on:
- Correctness (factual accuracy)
- Clarity (ease of understanding)
- Hallucination Risk (likelihood of made-up facts)
- Answer Completeness (how fully the question is answered)
- Conciseness (appropriate length, no unnecessary detail)

Respond ONLY in valid JSON like this:
{{
  "correctness": number,
  "clarity": number,
  "hallucination_risk": number,
  "answer_completeness": number,
  "conciseness": number,
  "reason": "short explanation"
}}
"""

    response = judge_llm.invoke([
        SystemMessage(content="You evaluate AI answers."),
        HumanMessage(content=prompt)
    ])

    return json.loads(response.content)



def main():
    with open("eval_inputs.json", "r", encoding="utf-8") as f:
        cases = json.load(f)

    llm = get_llm()
    graph = build_graph(llm=llm, experiment_name=EXPERIMENT_NAME)

  
    total_correctness = 0
    total_clarity = 0
    total_hallucination = 0
    total_answer_completeness = 0
    total_conciseness = 0

    print(f"\nRunning tracing eval: {EXPERIMENT_NAME}\n")

    for case in cases:
        question = case["user_input"]

        
        result = graph.invoke(
            {"user_input": question},
            config={"tags": [EXPERIMENT_NAME, case["id"]]}
        )

        answer = result["response"]

     
        scores = judge_answer(question, answer)

       
        total_correctness += scores["correctness"]
        total_clarity += scores["clarity"]
        total_hallucination += scores["hallucination_risk"]
        total_answer_completeness += scores["answer_completeness"]
        total_conciseness += scores["conciseness"]

        print(f"Eval ID: {case['id']}")
        print("Judge scores:", scores)
        print("-" * 40)

    n = len(cases)

    print("\n=== FINAL AVERAGE SCORES ===")
    print("Correctness:", round(total_correctness / n, 2))
    print("Clarity:", round(total_clarity / n, 2))
    print("Answer Completeness:", round(total_answer_completeness / n, 2))
    print("Conciseness:", round(total_conciseness / n, 2))
    print("Hallucination Risk:", round(total_hallucination / n, 2))
    print(f"\nFinished eval: {EXPERIMENT_NAME}")


if __name__ == "__main__":
    main()


