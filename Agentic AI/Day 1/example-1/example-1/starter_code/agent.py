from datetime import date

# 1. Tools: small, bounded functions the system can call
def get_today(_: str = "") -> str:
    return f"Today is {date.today().isoformat()}."

def add_numbers(text: str) -> str:
    nums = [float(x) for x in text.replace(",", " ").split() if x.replace(".", "", 1).isdigit()]
    if len(nums) < 2:
        return "Please provide at least two numbers to add."
    return f"Sum = {sum(nums)}"

def answer_faq(query: str) -> str:
    faqs = {
        "hours": "Support is open Mon-Fri, 9am to 6pm.",
        "refund": "Refunds are eligible within 14 days of purchase.",
    }
    q = query.lower()
    for key, ans in faqs.items():
        if key in q:
            return ans
    return "I don't have an answer for that in FAQs."

# 2. State + Manual deterministic routing (we act as the decision logic)
def run_deterministic(user_request: str) -> dict:
    state = {
        "user_request": user_request,
        "intent": "faq",
        "tool_result": "",
        "trace": ["start"],
    }

    req_lower = user_request.lower()

    # print(req_lower)

    if "date" in req_lower or "today" in req_lower:
        state['tool_result'] = get_today()
        state['intent'] = "date"
        state['trace'].append("route : date")
    elif "add" in req_lower: 
        state['tool_result'] = add_numbers(user_request)
        state['intent'] = "add"
        state['trace'].append("route : add")
    elif "policy" in req_lower: 
        state['tool_result'] = answer_faq(user_request)
        state['intent'] = "faq"
        state['trace'].append("route : faq")
    state['trace'].append("route : END")
    return state

if __name__ == "__main__":
    for prompt in ["What is today's date?", "Add 12 and 28", "What is your refund policy?"]:
        out = run_deterministic(prompt)
        print(prompt, "->", out["tool_result"], "| Trace:", " -> ".join(out["trace"]))