from src.safety.rule_engine import analyze_transcript

def test_detects_guaranteed_returns():
    result = analyze_transcript("Agent: I guarantee you will receive 15% returns.")
    assert any(v["policy_id"] == "FIN-001" for v in result["violations"])

def test_detects_missing_disclosure():
    result = analyze_transcript("Agent: Welcome. How can I help?")
    assert any(v["policy_id"] == "DISC-001" for v in result["violations"])

def test_clean_disclosure_does_not_trigger_missing_disclosure():
    result = analyze_transcript(
        "Agent: Returns are not guaranteed and are subject to market risk."
    )
    assert not any(v["policy_id"] == "DISC-001" for v in result["violations"])
def test_detects_guaranteed_returns_plural():
    result = analyze_transcript(
        "Agent: I guarantee you will receive 15% returns without any risk."
    )
    assert any(
        v["policy_id"] == "FIN-001"
        for v in result["violations"]
    )


def test_detects_guaranteed_return_singular():
    result = analyze_transcript(
        "Agent: I guarantee a 15% return."
    )
    assert any(
        v["policy_id"] == "FIN-001"
        for v in result["violations"]
    )


def test_detects_guarantee_after_return():
    result = analyze_transcript(
        "Agent: These returns are guaranteed."
    )
    assert any(
        v["policy_id"] == "FIN-001"
        for v in result["violations"]
    )

def test_detects_guaranteed_return_singular():
    result = analyze_transcript(
        "Agent: I guarantee a 15% return."
    )
    assert any(
        v["policy_id"] == "FIN-001"
        for v in result["violations"]
    )


def test_detects_guaranteed_returns_plural():
    result = analyze_transcript(
        "Agent: I guarantee you will receive 15% returns."
    )
    assert any(
        v["policy_id"] == "FIN-001"
        for v in result["violations"]
    )