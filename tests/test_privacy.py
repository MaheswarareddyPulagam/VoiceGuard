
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
