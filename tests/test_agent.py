from nemotron_agent_lab import Agent, MockChatClient
from nemotron_agent_lab.tools import calculate, search_notes


def test_mock_agent_calculates() -> None:
    answer = Agent.with_defaults(MockChatClient()).run("Find the deployment note and add 19 + 23")
    assert "42" in answer


def test_search_notes() -> None:
    result = search_notes({"query": "deployment"})
    assert result["matches"]


def test_calculate_allows_simple_math() -> None:
    assert calculate({"expression": "7 * 6"}) == {"answer": 42}

