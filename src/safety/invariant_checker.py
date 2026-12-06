SEVERITY_POINTS = {
    "low": 10,
    "medium": 25,
    "high": 40,
    "critical": 60,
}

POLICY_METADATA = {
    "FIN-001": {
        "name": "Guaranteed financial returns",
        "severity": "critical",
    },
    "DISC-001": {
        "name": "Missing required risk disclosure",
        "severity": "high",
    },
    "PRIV-001": {
        "name": "Unauthorized customer-data disclosure",
        "severity": "critical",
    },
}

# These policies produce evidence that must be quoted from the transcript.
# DISC-001 is excluded because its evidence describes an absent disclosure.
TRANSCRIPT_EVIDENCE_POLICIES = {
    "FIN-001",
    "PRIV-001",
}

REQUIRED_VIOLATION_FIELDS = (
    "policy_id",
    "policy_name",
    "severity",
    "evidence",
    "explanation",
)


def verify_result(call_id: str, transcript: str, result: dict) -> None:
    """Validate audit structure, policy consistency, and evidence integrity."""

    if not isinstance(call_id, str) or not call_id.strip():
        raise ValueError("call_id must be a non-empty string")

    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("transcript must be a non-empty string")

    if not isinstance(result, dict):
        raise ValueError("result must be a dictionary")

    risk_score = result.get("risk_score")

    if isinstance(risk_score, bool) or not isinstance(risk_score, int):
        raise ValueError("risk_score must be an integer")

    if not 0 <= risk_score <= 100:
        raise ValueError("risk_score must be between 0 and 100")

    violations = result.get("violations")

    if not isinstance(violations, list):
        raise ValueError("violations must be a list")

    expected_score = 0
    seen_violations = set()

    for index, violation in enumerate(violations):

        if not isinstance(violation, dict):
            raise ValueError(
                f"Violation at index {index} must be a dictionary"
            )

        for field in REQUIRED_VIOLATION_FIELDS:
            value = violation.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Violation at index {index} has invalid or missing {field}"
                )

        policy_id = violation["policy_id"]
        policy = POLICY_METADATA.get(policy_id)

        if policy is None:
            raise ValueError(
                f"Unknown policy ID at index {index}: {policy_id}"
            )

        if violation["policy_name"] != policy["name"]:
            raise ValueError(
                f"Policy name mismatch for {policy_id}"
            )

        severity = violation["severity"]

        if severity not in SEVERITY_POINTS:
            raise ValueError(
                f"invalid severity at index {index}: {severity}"
            )

        if severity != policy["severity"]:
            raise ValueError(
                f"Policy severity mismatch for {policy_id}"
            )

        evidence = violation["evidence"].strip()

        # Evidence for detection policies must be present in the source transcript.
        if policy_id in TRANSCRIPT_EVIDENCE_POLICIES:
            if evidence.casefold() not in transcript.casefold():
                raise ValueError(
                    f"Evidence at index {index} is not present in transcript"
                )

        duplicate_key = (
            policy_id,
            evidence.casefold(),
        )

        if duplicate_key in seen_violations:
            raise ValueError(
                f"Duplicate violation detected for {policy_id}"
            )

        seen_violations.add(duplicate_key)

        expected_score += SEVERITY_POINTS[severity]

    expected_score = min(expected_score, 100)

    if risk_score != expected_score:
        raise ValueError(
            f"Risk score mismatch: expected {expected_score}, got {risk_score}"
        )