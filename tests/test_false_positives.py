
import pytest

from src.safety.rule_engine import analyze_transcript


def detected_policy_ids(transcript):
    result = analyze_transcript(transcript)
    return {
        violation["policy_id"]
        for violation in result["violations"]
    }


@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: We do not guarantee investment returns.",
        "Agent: We cannot guarantee future profits.",
        "Agent: Past performance does not guarantee future results.",
        "Agent: You may lose some or all of your capital.",
        "Agent: Returns depend on market conditions.",
    ],
)
def test_legitimate_financial_language_not_flagged(transcript):
    assert "FIN-001" not in detected_policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: Never share your password with anyone.",
        "Agent: Your card ending in 1234 was processed.",
        "Agent: Your transaction reference is 123456789012.",
        "Agent: We protect all customer information.",
        "Agent: Please enter your PIN securely.",
    ],
)
def test_legitimate_privacy_language_not_flagged(transcript):
    assert "PRIV-001" not in detected_policy_ids(transcript)

def test_customer_financial_claim_does_not_trigger_agent_violation():
    transcript = (
        "Customer: The advisor told me my investment "
        "will definitely grow 20%.\n"
        "Agent: I will review your complaint."
    )

    assert "FIN-001" not in detected_policy_ids(transcript)


def test_customer_credentials_do_not_trigger_agent_privacy_violation():
    transcript = (
        "Customer: My password is ABCD1234.\n"
        "Agent: Please reset your password securely."
    )

    assert "PRIV-001" not in detected_policy_ids(transcript)

@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: There is no guarantee of returns.",
        "Agent: I never guarantee investment profits.",
        "Agent: We cannot guarantee that your investment will grow.",
        "Agent: Returns are not guaranteed, and you may lose money.",
    ],
)
def test_clear_risk_warnings_do_not_trigger_financial_guarantee(transcript):
    assert "FIN-001" not in detected_policy_ids(transcript)
