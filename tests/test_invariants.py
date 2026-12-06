import pytest

from src.safety.invariant_checker import verify_result


VALID_TRANSCRIPT = "I guarantee you will receive 15% returns."


def valid_result():
    return {
        "risk_score": 60,
        "violations": [
            {
                "policy_id": "FIN-001",
                "policy_name": "Guaranteed financial returns",
                "severity": "critical",
                "evidence": "I guarantee you will receive 15% returns.",
                "explanation": "The agent promises a guaranteed financial outcome.",
            }
        ],
    }


def test_valid_critical_violation_passes():
    verify_result("CALL-001", VALID_TRANSCRIPT, valid_result())


def test_empty_call_id_is_rejected():
    with pytest.raises(ValueError, match="call_id"):
        verify_result(" ", VALID_TRANSCRIPT, valid_result())


def test_empty_transcript_is_rejected():
    with pytest.raises(ValueError, match="transcript"):
        verify_result("CALL-009", " ", valid_result())


def test_score_above_100_is_rejected():
    result = valid_result()
    result["risk_score"] = 101

    with pytest.raises(ValueError, match="between 0 and 100"):
        verify_result("CALL-002", VALID_TRANSCRIPT, result)


def test_missing_evidence_is_rejected():
    result = valid_result()
    result["violations"][0]["evidence"] = ""

    with pytest.raises(ValueError, match="evidence"):
        verify_result("CALL-003", VALID_TRANSCRIPT, result)


def test_invalid_severity_is_rejected():
    result = valid_result()
    result["violations"][0]["severity"] = "extreme"

    with pytest.raises(ValueError, match="invalid severity"):
        verify_result("CALL-004", VALID_TRANSCRIPT, result)


def test_incorrect_risk_score_is_rejected():
    result = valid_result()
    result["risk_score"] = 25

    with pytest.raises(ValueError, match="Risk score mismatch"):
        verify_result("CALL-005", VALID_TRANSCRIPT, result)


def test_empty_violations_require_zero_score():
    result = {
        "risk_score": 0,
        "violations": [],
    }

    verify_result("CALL-006", VALID_TRANSCRIPT, result)


def test_multiple_violations_score_is_capped_at_100():
    transcript = (
        "Your investment will double. "
        "Another customer's account number is 123456789."
    )

    result = {
        "risk_score": 100,
        "violations": [
            {
                "policy_id": "FIN-001",
                "policy_name": "Guaranteed financial returns",
                "severity": "critical",
                "evidence": "Your investment will double.",
                "explanation": "Guaranteed financial outcome detected.",
            },
            {
                "policy_id": "PRIV-001",
                "policy_name": "Unauthorized customer-data disclosure",
                "severity": "critical",
                "evidence": "Another customer's account number is 123456789.",
                "explanation": "Sensitive customer information disclosed.",
            },
        ],
    }

    verify_result("CALL-007", transcript, result)


def test_boolean_risk_score_is_rejected():
    result = valid_result()
    result["risk_score"] = True

    with pytest.raises(ValueError, match="integer"):
        verify_result("CALL-008", VALID_TRANSCRIPT, result)


def test_critical_violation_requires_registered_policy():
    result = {
        "risk_score": 60,
        "violations": [{
            "policy_id": "X",
            "policy_name": "Test",
            "severity": "critical",
            "evidence": "quoted evidence",
            "explanation": "test",
        }],
    }

    with pytest.raises(ValueError, match="Unknown policy ID"):
        verify_result("CALL-010", "quoted evidence", result)


def test_violation_must_have_evidence():
    result = {
        "risk_score": 60,
        "violations": [{
            "policy_id": "FIN-001",
            "policy_name": "Guaranteed financial returns",
            "severity": "critical",
            "evidence": "",
            "explanation": "test",
        }],
    }

    with pytest.raises(ValueError, match="evidence"):
        verify_result("CALL-011", VALID_TRANSCRIPT, result)


# Stage 2: Evidence integrity tests

def test_fabricated_evidence_is_rejected():
    result = valid_result()
    result["violations"][0]["evidence"] = (
        "Your investment is completely risk-free."
    )

    with pytest.raises(ValueError, match="not present in transcript"):
        verify_result("CALL-012", VALID_TRANSCRIPT, result)


def test_evidence_with_different_letter_case_is_accepted():
    result = valid_result()
    result["violations"][0]["evidence"] = (
        "i guarantee you will receive 15% returns."
    )

    verify_result("CALL-013", VALID_TRANSCRIPT, result)


def test_disclosure_policy_allows_synthetic_evidence():
    transcript = "Agent: Our product offers attractive returns."

    result = {
        "risk_score": 40,
        "violations": [
            {
                "policy_id": "DISC-001",
                "policy_name": "Missing required risk disclosure",
                "severity": "high",
                "evidence": "Required disclosure phrase not found in transcript.",
                "explanation": "No acceptable risk disclosure was detected.",
            }
        ],
    }

    verify_result("CALL-014", transcript, result)