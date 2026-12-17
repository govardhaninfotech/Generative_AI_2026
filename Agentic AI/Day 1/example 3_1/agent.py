import os
from dotenv import load_dotenv
from datetime import date
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain.agents import create_agent  

load_dotenv()

@tool
def get_today() -> str:
    """Return today's date in ISO format."""
    return date.today().isoformat()

@tool
def add_two(a: float, b: float) -> float:
    """Add two numbers (a and b) and return their sum."""
    return a + b

@tool
def lookup_policy(topic: str) -> str:
    """Look up company policy for 'hours' or 'refund'."""
    data = {
        "hours": "Mon-Fri, 9am to 6pm.",
        "refund": "14-day return window.",
    }
    return data.get(topic.lower(), "Policy not found.")

def run_agentic(prompt: str) -> str:
    llm = ChatGroq(model="qwen/qwen3.8-27b", temperature=0)
    agent = create_agent(llm, tools=[get_today, add_two, lookup_policy])
    # 1. Print ASCII diagram in terminal (requires `grandalf` installed)
    print(agent.get_graph().draw_ascii())

    # 2. Print Mermaid diagram text (no extra package or network needed)
    #print(agent.get_graph().draw_mermaid())

    # 3. Inspect node names directly
    #print("Nodes:", list(agent.get_graph().nodes.keys()))
    result = agent.invoke({"messages": [("user", prompt)]})
    return result["messages"][-1].content

if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY"):
        print("Set GROQ_API_KEY to run the LLM-driven agent.")
    else:
        print(run_agentic("Add 15 and 25, and tell me today's date."))