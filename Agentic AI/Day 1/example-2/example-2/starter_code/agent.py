from datetime import date
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END
import time

class GraphState(TypedDict, total=False):
    user_request: str
    intent: Literal["date", "add", "faq"]
    answer: str
    steps: list[str]

def get_today_tool() -> str:
    return f"Today is {date.today().isoformat()}."

def add_tool(req: str) -> str:
    nums = [int(w) for w in req.split() if w.isdigit()]
    return f"Sum = {sum(nums)}" if len(nums) >= 2 else "Give me two or more numbers."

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
    return {"answer": add_tool(state["user_request"]), "steps": state["steps"] + ["tool:add"]}

def faq_node(state: GraphState) -> dict:
    return {"answer": faq_tool(state["user_request"]), "steps": state["steps"] + ["tool:faq"]}

def build_workflow():
    g = StateGraph(GraphState)
    g.add_node("classify", classify_node)
    g.add_node("date", date_node)
    g.add_node("add", add_node)
    g.add_node("faq", faq_node)

    g.add_edge(START, "classify")
    g.add_conditional_edges("classify", route_node, {"date": "date", "add": "add", "faq": "faq"})
    g.add_edge("date", END)
    g.add_edge("add", END)
    g.add_edge("faq", END)
    return g.compile()

if __name__ == "__main__":
    app = build_workflow()
    #print(app.get_graph().draw_ascii())
    
    res = app.invoke({"user_request": "add 10 20 30"})
    print(res["answer"], "|", " -> ".join(res["steps"]))
    '''
    print("\n--- Live Execution Output ---")
    for step in app.stream({"user_request": "add 10 20 30"}):
        for node_name, state_update in step.items():
            time.sleep(2)
            print(f"[{node_name}] -> {state_update}")
    '''