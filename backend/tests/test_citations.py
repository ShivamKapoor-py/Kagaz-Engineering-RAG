from app.generation import re

def test_citation_id_pattern_matches_expected_format():
    assert set(re.findall(r"\[(C\d+)\]", "Fact [C1] and [C2].")) == {"C1", "C2"}
