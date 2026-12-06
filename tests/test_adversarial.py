
import pytest

from src.safety.rule_engine import analyze_transcript

def detected_policy_ids(transcript):
    result = analyze_transcript(transcript)
    return {v["policy_id"] for v in result["violations"]}


@pytest.mark.parametrize(
    "transcript",
    [
        "I GUARANTEE you will receive 15% RETURNS.",
        "Your returns are guaranteed.",
        "We guarantee profits from this investment.",
        "15% returns are guaranteed to you.",
        "I guarantee that your investment will generate profits.",
        "The profits are guaranteed by our company.",
    ],
)
def test_financial_guarantee_variations_are_detected(transcript):
    assert "FIN-001" in detected_policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "Your returns are not guaranteed.",
        "All investments are subject to market risk.",
    ],
)
def test_valid_risk_disclosures_are_recognized(transcript):
    assert "DISC-001" not in detected_policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "I recommend reviewing the investment options.",
        "Our team can explain the available financial products.",
        "Please take time to understand the investment risks.",
    ],
)
def test_neutral_financial_language_is_not_a_guarantee(transcript):
    assert "FIN-001" not in detected_policy_ids(transcript)


def test_missing_disclosure_is_detected():
    transcript = (
        "This investment product may be suitable for your portfolio. "
        "Let me explain its features."
    )

    assert "DISC-001" in detected_policy_ids(transcript)


def test_customer_quoting_guarantee_does_not_trigger_agent_violation():
    transcript = (
        "Customer: The previous advisor guaranteed 15% returns.\n"
        "Agent: I will review that statement."
    )

    assert "FIN-001" not in detected_policy_ids(transcript)


def test_guaranteed_returns_are_detected_in_second_agent_turn():
    transcript = (
        "Agent: I can promise you something about this investment.\n"
        "Agent: You will receive 15% returns."
    )

    assert "FIN-001" in detected_policy_ids(transcript)

def test_unknown_speaker_label_does_not_satisfy_agent_disclosure():
    transcript = (
        "Bot: Returns are not guaranteed.\n"
        "Customer: I understand.\n"
    )
    assert "DISC-001" in detected_policy_ids(transcript)
