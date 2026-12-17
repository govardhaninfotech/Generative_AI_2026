import pytest
from agent import run_agent, safe_calculate

def test_calculator_tool_route():
    result = run_agent("Calculate: 125 * 8")
    assert result["tool_name"] == "calculator"
    assert result["tool_result"] == "1000.0"
    assert "tool:calculator" in result["steps"]

def test_date_route():
    result = run_agent("What is today's date?")
    assert result["tool_name"] == "date"
    assert len(result["tool_result"]) == 10

def test_lookup_route():
    result = run_agent("Look up the IT helpdesk")
    assert result["tool_name"] == "information_lookup"
    assert "helpdesk" in result["tool_result"].lower()

def test_unsafe_expression_rejected():
    with pytest.raises((ValueError, SyntaxError)):
        safe_calculate("__import__('os').system('echo unsafe')")

def test_empty_request_clarifies():
    result = run_agent("")
    assert result["intent"] == "clarify"
    assert "clarify" in result["response"].lower()
