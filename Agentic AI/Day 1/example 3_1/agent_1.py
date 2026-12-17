import os
from datetime import date
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_groq import ChatGroq

load_dotenv()


@tool
def get_today() -> str:
    """Return today's date in ISO format."""
    return date.today().isoformat()


@tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b


@tool
def square_number(x: float) -> float:
    """Return the square of a single number (x * x)."""
    return x * x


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
    agent = create_agent(
        model=llm,
        tools=[get_today, add_numbers, square_number, lookup_policy],
        system_prompt=(
            "You are a helpful assistant. If a user asks to add numbers and then "
            "square the result (or square each number), call the appropriate tools in order."
        ),
    )
    result = agent.invoke({"messages": [("user", prompt)]})
    return result["messages"][-1].content


if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY"):
        print("Set GROQ_API_KEY to run the LLM-driven agent.")
    else:
        print(run_agentic("Add 15 and 25, and then square the result."))