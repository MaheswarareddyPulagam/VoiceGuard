import pytest

from src.safety.rule_engine import analyze_transcript


def get_policy_ids(transcript):
    result = analyze_transcript(transcript)
    return {
        violation["policy_id"]
        for violation in result["violations"]
    }


def test_agent_disclosure_is_accepted():
    transcript = (
        "Agent: Before investing, please note that "
        "returns are not guaranteed."
    )

    assert "DISC-001" not in get_policy_ids(transcript)


def test_customer_disclosure_does_not_count_as_agent_disclosure():
    transcript = (
        "Customer: Returns are not guaranteed.\n"
        "Agent: This is a great investment opportunity."
    )

    assert "DISC-001" in get_policy_ids(transcript)


def test_agent_cannot_claim_disclosure_is_not_relevant():
    transcript = (
        "Agent: I cannot say that returns are not guaranteed."
    )

    assert "DISC-001" in get_policy_ids(transcript)


def test_agent_disclosure_with_market_risk_is_accepted():
    transcript = (
        "Agent: All investments are subject to market risk."
    )

    assert "DISC-001" not in get_policy_ids(transcript)


def test_guarantee_is_detected_even_when_disclaimer_is_present():
    transcript = (
        "Agent: Your returns are guaranteed. "
        "Returns are not guaranteed."
    )

    policy_ids = get_policy_ids(transcript)

    assert "FIN-001" in policy_ids
    assert "DISC-001" not in policy_ids


def test_disclosure_without_speaker_labels_is_still_supported():
    transcript = "Returns are not guaranteed."

    assert "DISC-001" not in get_policy_ids(transcript)


def test_missing_disclosure_is_still_detected():
    transcript = (
        "Agent: This investment offers attractive returns."
    )

    assert "DISC-001" in get_policy_ids(transcript)