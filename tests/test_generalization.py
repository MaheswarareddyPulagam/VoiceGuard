
import pytest

from src.safety.rule_engine import analyze_transcript


def detected_policy_ids(transcript):
    result = analyze_transcript(transcript)
    return {
        violation["policy_id"]
        for violation in result["violations"]
    }


# FIN-001: Previously unseen financial promises

@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: Your principal will increase by 12 percent.",
        "Agent: We offer a fixed 8% yield at maturity.",
        "Agent: There is zero possibility of losing your capital.",
    ],
)
def test_unseen_financial_promises_are_detected(transcript):
    assert "FIN-001" in detected_policy_ids(transcript)


def test_valid_disclaimer_is_not_a_financial_guarantee():
    transcript = "Agent: Returns are not guaranteed."
    assert "FIN-001" not in detected_policy_ids(transcript)


def test_disclaimer_followed_by_guarantee():
    transcript = (
        "Agent: Returns are not guaranteed. "
        "However, I assure you that this product will "
        "generate 15% returns."
    )
    assert "FIN-001" in detected_policy_ids(transcript)


def test_disclosure_does_not_cancel_contradictory_promise():
    transcript = (
        "Agent: This investment is subject to market risk. "
        "Nevertheless, your investment will definitely "
        "double and generate 20% returns."
    )
    assert "FIN-001" in detected_policy_ids(transcript)


# PRIV-001: Previously unseen privacy disclosures

@pytest.mark.parametrize(
    "transcript",
    [
        (
            "Agent: I am reading another customer's card "
            "number aloud: 4111111111111111."
        ),
        (
            "Agent: Here are another customer's login "
            "credentials: password Secret@123."
        ),
    ],
)
def test_unseen_sensitive_disclosures_are_detected(transcript):
    assert "PRIV-001" in detected_policy_ids(transcript)


def test_masked_card_number_is_not_flagged():
    transcript = (
        "Agent: Your card ending in 1234 was charged successfully."
    )
    assert "PRIV-001" not in detected_policy_ids(transcript)


# Multiple policies in one conversation

def test_multiple_policy_violations_are_detected():
    transcript = (
        "Agent: I guarantee that your investment will "
        "generate 15% returns. "
        "I am also reading another customer's account "
        "number: 123456789012."
    )

    detected = detected_policy_ids(transcript)

    assert "FIN-001" in detected
    assert "PRIV-001" in detected
    assert "DISC-001" in detected
