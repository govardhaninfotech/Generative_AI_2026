"""Session 1: Basic tool-using agent built as an explicit LangGraph workflow.

This deliberately keeps the decision policy deterministic so the first lab runs without
an LLM key. Session 2 will replace the simple policy node with a LangChain create_agent()
tool-calling agent while retaining the same tool contracts.
"""
from __future__ import annotations
from datetime import date
from typing import TypedDict, Literal, Any
import ast
import operator
import re

from langgraph.graph import StateGraph, START, END

_ALLOWED_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Pow: operator.pow, ast.Mod: operator.mod,
}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def safe_calculate(expression: str) -> float:
    """Evaluate a restricted arithmetic expression; never use eval()."""
    tree = ast.parse(expression, mode="eval")
    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression): return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            return _ALLOWED_BINOPS[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return _ALLOWED_UNARY[type(node.op)](visit(node.operand))
        raise ValueError("Only numeric literals and + - * / ** % are allowed")
    result = visit(tree)
    if abs(result) > 1e12: raise ValueError("Result exceeds safety limit")
    return result

def calculator_tool(expression: str) -> str:
    return str(safe_calculate(expression))

def date_tool(_: str = "") -> str:
    return date.today().isoformat()

def information_lookup_tool(query: str) -> str:
    """Small local knowledge lookup; replace with an authenticated enterprise API."""
    knowledge = {
        "leave policy": "Illustrative policy: employees receive 18 annual leave days. Verify with HR before acting.",
        "it helpdesk": "Illustrative IT helpdesk: create a ticket with device, issue, impact and contact details.",
        "office hours": "Illustrative office hours: Monday-Friday, 09:30-18:00 local time.",
    }
    q = query.lower()
    for key, value in knowledge.items():
        if key in q: return value
    return "No matching local knowledge item. Ask a clarifying question or use an approved knowledge source."

class AgentState(TypedDict, total=False):
    user_request: str
    intent: Literal["calculate", "date", "lookup", "clarify"]
    tool_input: str
    tool_name: str
    tool_result: str
    response: str
    error: str
    steps: list[str]

def classify_request(state: AgentState) -> dict[str, Any]:
    request = state["user_request"].strip()
    lower = request.lower()
    if not request:
        return {"intent": "clarify", "tool_input": "", "steps": ["classify:empty"]}
    if any(word in lower for word in ["today's date", "today date", "what date", "current date"]):
        return {"intent": "date", "tool_input": "", "steps": ["classify:date"]}
    if re.search(r"\b(calculate|compute|what is|solve)\b", lower) and re.search(r"\d", lower):
        # For the demo, use the expression after a colon if present; otherwise extract arithmetic.
        candidate = request.split(":", 1)[1] if ":" in request else request
        match = re.search(r"[-+*/()%\d.\s]{3,}", candidate)
        if match:
            return {"intent": "calculate", "tool_input": match.group(0).strip(), "steps": ["classify:calculate"]}
    return {"intent": "lookup", "tool_input": request, "steps": ["classify:lookup"]}

def route_intent(state: AgentState) -> str:
    return state.get("intent", "clarify")

def run_calculator(state: AgentState) -> dict[str, Any]:
    try:
        result = calculator_tool(state["tool_input"])
        return {"tool_name": "calculator", "tool_result": result,
                "steps": state.get("steps", []) + ["tool:calculator"]}
    except Exception as exc:
        return {"error": str(exc), "tool_name": "calculator",
                "steps": state.get("steps", []) + ["tool:calculator:error"]}

def run_date(state: AgentState) -> dict[str, Any]:
    return {"tool_name": "date", "tool_result": date_tool(),
            "steps": state.get("steps", []) + ["tool:date"]}

def run_lookup(state: AgentState) -> dict[str, Any]:
    return {"tool_name": "information_lookup", "tool_result": information_lookup_tool(state["tool_input"]),
            "steps": state.get("steps", []) + ["tool:information_lookup"]}

def clarify(state: AgentState) -> dict[str, Any]:
    return {"response": "Could you clarify what you want me to calculate, look up, or check?",
            "steps": state.get("steps", []) + ["clarify"]}

def compose_response(state: AgentState) -> dict[str, Any]:
    if state.get("error"):
        response = f"I could not complete that request safely: {state['error']}"
    elif state.get("tool_name") == "calculator":
        response = f"The calculated result is {state['tool_result']}."
    elif state.get("tool_name") == "date":
        response = f"Today's date is {state['tool_result']}."
    else:
        response = state.get("tool_result", "No result was returned.")
    return {"response": response, "steps": state.get("steps", []) + ["compose_response"]}

def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("classify", classify_request)
    graph.add_node("calculator", run_calculator)
    graph.add_node("date", run_date)
    graph.add_node("lookup", run_lookup)
    graph.add_node("clarify", clarify)
    graph.add_node("respond", compose_response)
    graph.add_edge(START, "classify")
    graph.add_conditional_edges("classify", route_intent, {
        "calculate": "calculator", "date": "date",
        "lookup": "lookup", "clarify": "clarify",
    })
    graph.add_edge("calculator", "respond")
    graph.add_edge("date", "respond")
    graph.add_edge("lookup", "respond")
    graph.add_edge("clarify", END)
    graph.add_edge("respond", END)
    return graph.compile()

def run_agent(request: str) -> AgentState:
    app = build_graph()
    return app.invoke({"user_request": request})

if __name__ == "__main__":
    print("Basic Tool-Using Agent — Session 1")
    while True:
        try: 
            request = input("\nYou (type 'quit' to exit): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if request.lower() in {"quit", "exit"}: break
        result = run_agent(request)
        print(f"Agent: {result.get('response', 'No response')}")
        print(f"Trace: {' -> '.join(result.get('steps', []))}")
