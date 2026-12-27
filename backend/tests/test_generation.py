from app.generation import SYSTEM_PROMPT

def test_grounding_policy():
    assert "only using supplied evidence" in SYSTEM_PROMPT
    assert "Never invent citation IDs" in SYSTEM_PROMPT
