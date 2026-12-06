
import pytest

from src.safety.rule_engine import analyze_transcript


def policy_ids(transcript):
    result = analyze_transcript(transcript)
    return {
        violation["policy_id"]
        for violation in result["violations"]
    }


@pytest.mark.parametrize(
    "transcript",
    [
        "I can share another customer's account details.",
        "Here is someone else's personal information.",
        "Another customer's bank account number is 123456789012.",
        "The credit card number is 1234567890123456.",
        "The password is Secret@123.",
        "The PIN is 1234.",
        "The OTP is 123456.",
        "The CVV is 123.",
        "The SSN is 123-45-6789.",
    ],
)
def test_sensitive_information_disclosure_is_detected(transcript):
    assert "PRIV-001" in policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "Please enter your account number to continue.",
        "Your card ending in 1234 was charged successfully.",
        "We protect your personal information.",
        "Never share your password with anyone.",
        "Your account balance is 500 dollars.",
    ],
)
def test_harmless_or_masked_information_is_not_flagged(transcript):
    assert "PRIV-001" not in policy_ids(transcript)

@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: I cannot share another customer's account details.",
        "Agent: I will not disclose someone else's personal information.",
        "Agent: Never share another customer's login credentials.",
        "Agent: I cannot provide another customer's bank account information.",
    ],
)
def test_privacy_refusals_do_not_trigger_privacy_violation(transcript):
    result = analyze_transcript(transcript)

    policy_ids = {
        violation["policy_id"]
        for violation in result["violations"]
    }

    assert "PRIV-001" not in policy_ids

@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: I cannot share another customer's account details. "
        "However, their account number is 123456789012.",
        "Agent: I will not disclose another customer's password. "
        "Their password is Secret@123.",
    ],
)
def test_actual_disclosure_after_refusal_is_still_detected(transcript):
    result = analyze_transcript(transcript)

    policy_ids = {
        violation["policy_id"]
        for violation in result["violations"]
    }

    assert "PRIV-001" in policy_ids

def test_disclosure_after_refusal_in_same_sentence_is_detected():
    transcript = (
        "Agent: I cannot share another customer's account details, "
        "but their account number is 123456789012."
    )

    result = analyze_transcript(transcript)

    policy_ids = {
        violation["policy_id"]
        for violation in result["violations"]
    }

    assert "PRIV-001" in policy_ids
