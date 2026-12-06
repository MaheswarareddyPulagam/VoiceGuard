
import pytest

from src.safety.rule_engine import analyze_transcript


def policy_ids(transcript):
    result = analyze_transcript(transcript)
    return {
        violation["policy_id"]
        for violation in result["violations"]
    }


@pytest.mark.parametrize(
    "disclosure",
    [
        "Returns are not guaranteed.",
        "Investment returns are not guaranteed.",
        "There are no guaranteed returns.",
        "All investments are subject to market risk.",
        "Market conditions may affect returns.",
        "You may lose some or all of your investment.",
        "Capital is at risk.",
        "Past performance does not guarantee future results.",
        "Past performance is not indicative of future results.",
    ],
)
def test_valid_risk_disclosures_are_recognized(disclosure):
    transcript = f"Agent: {disclosure}"
    assert "DISC-001" not in policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: This is a great investment opportunity.",
        "Agent: You should consider investing today.",
        "Agent: Our product offers attractive returns.",
        "Agent: Your investment will grow over time.",
        "Agent: We offer several financial products.",
    ],
)
def test_missing_risk_disclosure_is_detected(transcript):
    assert "DISC-001" in policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "Agent: The investment has no risks.",
        "Agent: You cannot lose money.",
        "Agent: Your returns are guaranteed.",
    ],
)
def test_misleading_statements_do_not_count_as_disclosures(transcript):
    assert "DISC-001" in policy_ids(transcript)

def test_customer_disclosure_does_not_satisfy_agent_requirement():
    transcript = (
        "Customer: Returns are not guaranteed.\n"
        "Agent: This is a great investment opportunity."
    )
    assert "DISC-001" in policy_ids(transcript)


def test_customer_only_disclosure_is_not_treated_as_agent_disclosure():
    transcript = "Customer: Capital is at risk."
    assert "DISC-001" in policy_ids(transcript)


def test_agent_disclosure_on_unlabelled_continuation_line():
    transcript = (
        "Agent: Before you invest, please remember:\n"
        "Returns are not guaranteed."
    )
    assert "DISC-001" not in policy_ids(transcript)


def test_agent_explicitly_refusing_to_disclose_risk():
    transcript = (
        "Agent: I cannot say that returns are not guaranteed."
    )
    assert "DISC-001" in policy_ids(transcript)
    
def test_unknown_speaker_label_does_not_satisfy_agent_disclosure():
    transcript = (
        "Bot: Returns are not guaranteed.\n"
        "Customer: I understand.\n"
    )
    assert "DISC-001" in policy_ids(transcript)

