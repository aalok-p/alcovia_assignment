import pytest

TOOLS = [
    "list_students",
    "get_roadmap",
    "list_sessions",
    "get_progress",
    "search_faqs",
    "reschedule_session",
    "escalate_to_coach",
    "log_feedback",
]

@pytest.mark.parametrize("tool", TOOLS)
def test_samples(client, samples, tool):
    response = client.post(f"/tools/{tool}", json=samples[tool]["request"]).json()
    assert response == samples[tool]["response"]
