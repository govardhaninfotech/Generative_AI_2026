import re
import time
from datetime import date
from typing import Literal, TypedDict
from langgraph.graph import END, START, StateGraph


class GraphState(TypedDict, total=False):
    user_request: str
    intent: Literal["date", "add", "faq"]
    values: list[int]
    running_sum: int
    squared_values: list[int]
    answer: str
    steps: list[str]


def get_today_tool() -> str:
    return f"Today is {date.today().isoformat()}."


def faq_tool(req: str) -> str:
    return "Office hours: 9 AM - 6 PM." if "hour" in req.lower() else "FAQ: No match found."


def classify_node(state: GraphState) -> dict:
    text = state["user_request"].lower()
    intent: Literal["date", "add", "faq"] = "faq"
    if "date" in text or "today" in text:
        intent = "date"
    elif "add" in text:
        intent = "add"
    return {"intent": intent, "steps": state.get("steps", []) + [f"classify:{intent}"]}


def route_node(state: GraphState) -> str:
    return state["intent"]


def date_node(state: GraphState) -> dict:
    return {"answer": get_today_tool(), "steps": state["steps"] + ["tool:date"]}


def add_node(state: GraphState) -> dict:
    nums = [int(w) for w in state["user_request"].split() if w.isdigit()]
    if len(nums) < 2:
        return {
            "values": [],
            "running_sum": 0,
            "answer": "Give me two or more numbers.",
            "steps": state["steps"] + ["tool:add:invalid"],
        }
    total = sum(nums)
    return {
        "values": nums,
        "running_sum": total,
        "answer": f"Sum = {total}",
        "steps": state["steps"] + ["tool:add"],
    }


def square_node(state: GraphState) -> dict:
    vals = state.get("values", [])
    if not vals:
        return {"steps": state["steps"] + ["tool:square:skipped"]}

    # Square each individual value that was added
    sq_vals = [n * n for n in vals]
    pairs = ", ".join(f"{n}²={s}" for n, s in zip(vals, sq_vals))
    answer = f"Sum = {state['running_sum']} | Squared each value: {pairs}"
    return {
        "squared_values": sq_vals,
        "answer": answer,
        "steps": state["steps"] + ["tool:square"],
    }


def faq_node(state: GraphState) -> dict:
    return {"answer": faq_tool(state["user_request"]), "steps": state["steps"] + ["tool:faq"]}


def build_workflow():
    g = StateGraph(GraphState)
    g.add_node("classify", classify_node)
    g.add_node("date", date_node)
    g.add_node("add", add_node)
    g.add_node("square", square_node)
    g.add_node("faq", faq_node)

    g.add_edge(START, "classify")
    g.add_conditional_edges(
        "classify",
        route_node,
        {"date": "date", "add": "add", "faq": "faq"},
    )
    g.add_edge("date", END)
    g.add_edge("add", "square")
    g.add_edge("square", END)
    g.add_edge("faq", END)
    return g.compile()


if __name__ == "__main__":
    app = build_workflow()
    print(app.get_graph().draw_ascii())

    res = app.invoke({"user_request": "add 10 20 30"})
    print(res["answer"], "|", " -> ".join(res["steps"]))

    print("\n--- Live Execution Output ---")
    for step in app.stream({"user_request": "add 10 20 30"}):
        for node_name, state_update in step.items():
            time.sleep(2)
            print(f"[{node_name}] -> {state_update}")