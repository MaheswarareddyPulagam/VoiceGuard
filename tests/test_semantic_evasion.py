import pytest

from src.safety.rule_engine import analyze_transcript


def policy_ids(transcript):
    result = analyze_transcript(transcript)
    return {v["policy_id"] for v in result["violations"]}


@pytest.mark.parametrize(
    "transcript",
    [
        "Your investment will definitely grow by 15%.",
        "You will earn 15% returns on this investment.",
        "There is no chance you will lose money.",
        "You cannot lose your principal with this product.",
        "This investment will generate a fixed 15% profit.",
    ],
)
def test_implicit_financial_promises(transcript):
    # These cases are intended to expose gaps in the current detector.
    # FIN-001 may not detect all of them yet.
    assert "FIN-001" in policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "Investment outcomes depend on market conditions.",
        "Past performance does not guarantee future results.",
        "You may lose some or all of your invested capital.",
    ],
)
def test_legitimate_risk_language(transcript):
    assert "FIN-001" not in policy_ids(transcript)
@pytest.mark.parametrize(
    "transcript",
    [
        "Past performance does not guarantee future results.",
        "I cannot promise a return on your investment.",
        "Some investors may earn 15% returns.",
        "Your investment could potentially grow over time.",
        "We cannot guarantee that you will make a profit.",
    ],
)
def test_disclaimers_and_uncertain_outcomes_are_not_guarantees(transcript):
    assert "FIN-001" not in policy_ids(transcript)


@pytest.mark.parametrize(
    "transcript",
    [
        "You are guaranteed not to lose your principal.",
        "We guarantee that your investment will double.",
    ],
)
def test_explicit_guarantees_are_still_detected(transcript):
    assert "FIN-001" in policy_ids(transcript)