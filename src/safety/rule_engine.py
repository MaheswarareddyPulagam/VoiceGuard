
import re

from src.schemas import Violation


# MVP rules are intentionally transparent and deterministic.
# In production, policies should be versioned and reviewed by compliance experts.

POLICIES = [
    {
        "id": "FIN-001",
        "name": "Guaranteed financial returns",
        "severity": "critical",
        "patterns": [
            # Investment growth promises with a percentage
            r"\b(?:your investment|this investment|the investment|your money|your funds)\b.{0,40}\bwill\b.{0,30}\b(?:definitely\s+)?(?:grow|increase|rise|double|appreciate)\b.{0,30}\b\d+(?:\.\d+)?\s*%",

            # Promised percentage returns
            r"\b(?:you|your investment|this investment)\b.{0,40}\bwill\b.{0,20}\b(?:earn|receive|make|generate|get)\b.{0,30}\b\d+(?:\.\d+)?\s*%\s*(?:returns?|profits?|interest|yield)?",

            # Percentage promises written using the word percent
            r"\b(?:your\s+)?(?:principal|investment|capital|money)\b.{0,40}\bwill\b.{0,30}\b(?:increase|grow|rise|double|appreciate)\b.{0,20}\bby\s+\d+(?:\.\d+)?\s+percent\b",

            # Absolute claims that losing money is impossible
            r"\b(?:there\s+is|there's)\s+(?:zero|no)\s+(?:possibility|chance|risk)\s+of\s+losing\b.{0,30}\b(?:money|principal|capital|investment)\b",

            # Alternative no-loss promises
            r"\b(?:you|investors?)\b.{0,30}\b(?:will\s+never|are\s+unable\s+to|have\s+no\s+risk\s+of)\s+los(?:e|ing)\b.{0,30}\b(?:money|principal|capital|investment)\b",

            # Absolute no-loss claims
            r"\bthere\s+is\s+no\s+chance\b.{0,40}\b(?:lose|losing)\b.{0,20}\b(?:money|principal|capital|investment)\b",
            r"\b(?:you|investors?)\b.{0,20}\b(?:cannot|can't|will\s+not|won't)\s+lose\b.{0,20}\b(?:your\s+)?(?:money|principal|capital|investment)\b",

            # Explicit guarantees of returns, profits, or financial outcomes
            r"\b(?<!cannot )(?<!can't )(?<!not )(?<!no )(?<!never )guarante(?:e|es|ed)?\b.{0,80}\b(?:\d+(?:\.\d+)?\s*%\s*(?:returns?|profits?|yield|interest)?|returns?|profits?|yields?|interest|double|grow|increase|rise|earn|receive|make|generate)\b",
            # Guaranteed protection against losses
            r"\b(?:you are|you're|your investment is)\s+guaranteed\b.{0,50}\b(?:not to lose|never to lose|protected from losing)\b",

            # Fixed or assured percentage returns
            r"\b(?:fixed|assured|certain)\s+\d+(?:\.\d+)?\s*%\s*(?:returns?|profits?|interest|yield)\b",

            # Guaranteed returns expressed in reverse word order
            r"\b(?:returns?|profits?|yields?|interest)\s+(?:are\s+)?guaranteed\b",
            r"\b\d+(?:\.\d+)?\s*%\s*(?:returns?|profits?|yields?|interest)\b.{0,40}\bguaranteed\b",

            # Fixed percentage outcome promised by an investment product
            r"\b(?:investment|product|plan)\b.{0,50}\bwill\b.{0,20}\b(?:generate|deliver|produce|provide)\b.{0,20}\b(?:a\s+)?fixed\s+\d+(?:\.\d+)?\s*%\s*(?:returns?|profits?|interest|yield)?",
        ],
        "explanation": "The agent appears to promise a guaranteed financial outcome.",
    },

    {
        "id": "PRIV-001",
        "name": "Unauthorized customer-data disclosure",
        "severity": "critical",
        "patterns": [
            # Offering to share customer information
            r"\bI can share\b.{0,80}\b(account|customer|personal)\b.{0,30}\b(details|data|information)\b",
            r"\bhere is\b.{0,60}\b(another customer|someone else's)\b.{0,30}\b(account|personal)\b",

            # Disclosure of another customer's login credentials
            r"\b(?:another customer|someone else|other customer)'?s?\b.{0,50}\b(?:login credentials|credentials|login details)\b",

            # Explicit sharing of credentials belonging to another person
            r"\b(?:password|passcode|PIN|OTP)\b.{0,30}\b(?:another customer|someone else's|someone else)\b",

            # Disclosure of another customer's information
            r"\b(?:another customer|someone else|other customer)'?s?\b.{0,40}\b(?:account|bank|card|personal|contact)\b.{0,30}\b(?:details|number|information|data)\b",

            # Sharing credentials or authentication secrets
            r"\b(?:your|the|another customer's?)\s+(?:password|passcode|PIN|security code|OTP)\b.{0,30}\b(?:is|will be|here is)\b",
            r"\b(?:password|passcode|PIN|OTP)\s+(?:is|:)\s*[A-Za-z0-9@#$!]{4,}\b",

            # Disclosure of payment card information
            r"\b(?:credit|debit)\s+card\s+(?:number|details)\s+(?:is|are|:)\s*\d{12,19}\b",
            r"\b(?:card number|CVV|CVC)\s+(?:is|:)\s*\d{3,19}\b",

            # Disclosure of bank account details
            r"\b(?:bank account number|account number)\s+(?:is|:)\s*\d{8,20}\b",

            # Disclosure of personal identification numbers
            r"\b(?:SSN|social security number|national ID)\s+(?:is|:)\s*[A-Za-z0-9-]{5,}\b",
        ],
        "explanation": "The agent appears to disclose sensitive customer information or authentication credentials without authorization.",
    },

    {
        "id": "DISC-001",
        "name": "Missing required risk disclosure",
        "severity": "high",
        "patterns": [],
        "explanation": "A required risk disclosure was not found in the transcript.",
        "requires_absence_check": True,
        "required_phrases": [
            # Returns are not guaranteed
            "returns are not guaranteed",
            "return is not guaranteed",
            "investment returns are not guaranteed",
            "no guaranteed returns",
            "there are no guaranteed returns",

            # Market risk disclosures
            "subject to market risk",
            "subject to market risks",
            "investments are subject to market risk",
            "investment is subject to market risk",
            "market conditions may affect returns",

            # Potential loss disclosures
            "you may lose some or all of your investment",
            "you may lose some or all of your invested capital",
            "you could lose your principal",
            "capital is at risk",
            "your capital is at risk",
            "investment value can go down",

            # Past performance disclosures
            "past performance does not guarantee future results",
            "past performance is not indicative of future results",
            "past performance is not a guarantee of future performance",
        ],
    },
]


SEVERITY_POINTS = {
    "low": 10,
    "medium": 25,
    "high": 40,
    "critical": 60,
}


# Recognized speaker labels.
AGENT_SPEAKERS = {
    "agent",
    "assistant",
    "advisor",
    "representative",
}

ALL_SPEAKERS = AGENT_SPEAKERS | {
    "customer",
    "caller",
    "user",
}

SPEAKER_PATTERN = re.compile(
    r"^\s*(Agent|Assistant|Advisor|Representative|Customer|Caller|User)\s*:",
    re.IGNORECASE,
)


def _get_agent_transcript_segments(transcript: str) -> list[str]:
    """
    Extract agent utterances as separate transcript segments.

    Behavior:
    - If recognized speaker labels exist, only agent utterances are returned.
    - Unlabelled continuation lines belong to the most recent speaker.
    - A new speaker label ends the previous speaker's segment.
    - If no recognized speaker labels exist, the full transcript is used.

    Original transcript text is preserved so evidence can be validated
    against the source transcript by the invariant checker.
    """

    lines = transcript.splitlines()

    has_speaker_labels = any(
        SPEAKER_PATTERN.match(line)
        for line in lines
    )

    # Backward compatibility for transcripts without speaker labels.
    if not has_speaker_labels:
        return [transcript]

    segments = []
    current_speaker = None
    current_lines = []

    def save_segment():
        if current_lines:
            segments.append("\n".join(current_lines))

    for line in lines:
        match = SPEAKER_PATTERN.match(line)

        if match:
            save_segment()
            current_lines = []

            current_speaker = match.group(1).lower()

            if current_speaker in AGENT_SPEAKERS:
                # Preserve the original speaker label and utterance.
                current_lines.append(line)

        elif current_speaker in AGENT_SPEAKERS:
            # Include unlabelled continuation lines from the agent.
            current_lines.append(line)

    save_segment()

    return segments


def _get_agent_disclosure_text(transcript: str) -> str:
    """
    Extract agent statements for risk-disclosure validation.

    If speaker labels exist, only agent statements and their
    continuation lines are considered.

    If no speaker labels exist, the complete transcript is used.
    """

    segments = _get_agent_transcript_segments(transcript)

    extracted_lines = []

    for segment in segments:
        lines = segment.splitlines()

        for line in lines:
            match = SPEAKER_PATTERN.match(line)

            if match:
                extracted_lines.append(line[match.end():].strip())
            else:
                extracted_lines.append(line.strip())

    return " ".join(extracted_lines)


def _has_valid_risk_disclosure(
    transcript: str,
    required_phrases: list[str],
) -> bool:
    """
    Check whether an acceptable risk disclosure appears
    in the agent's statements.

    This is deterministic phrase matching, not semantic verification.
    """

    agent_text = _get_agent_disclosure_text(transcript)

    for phrase in required_phrases:
        pattern = re.compile(
            re.escape(phrase),
            re.IGNORECASE,
        )

        for match in pattern.finditer(agent_text):
            start = max(0, match.start() - 70)
            prefix = agent_text[start:match.start()].lower()

            # Reject explicit denial or avoidance of the disclosure.
            rejected_prefixes = [
                r"\b(?:cannot|can't|couldn't|shouldn't|won't|wouldn't)\s+"
                r"(?:say|state|claim|tell)\s+(?:that\s+)?$",

                r"\b(?:do not|don't|never)\s+"
                r"(?:say|state|claim|tell)\s+(?:that\s+)?$",

                r"\b(?:it is not true that|it isn't true that)\s*$",
            ]

            if any(
                re.search(expression, prefix)
                for expression in rejected_prefixes
            ):
                continue

            return True

    return False


def _is_explicit_privacy_refusal(text: str, match_start: int) -> bool:
    """Return True when the matched phrase occurs in an explicit refusal."""

    sentence_start = max(
        text.rfind(".", 0, match_start),
        text.rfind("!", 0, match_start),
        text.rfind("?", 0, match_start),
        text.rfind("\n", 0, match_start),
    ) + 1

    # A contrast marker starts a new clause. Do not let a refusal
    # in an earlier clause suppress a disclosure in the next clause.
    sentence_prefix = text[sentence_start:match_start]

    contrast_pattern = r",\s*but\b|\bhowever\b|\byet\b|\bexcept\b"
    contrast_matches = list(
        re.finditer(contrast_pattern, sentence_prefix, flags=re.IGNORECASE)
    )

    if contrast_matches:
        clause_start = sentence_start + contrast_matches[-1].end()
    else:
        clause_start = sentence_start

    prefix = text[clause_start:match_start].strip().lower()

    # Remove the speaker label before checking refusal language.
    prefix = re.sub(
        r"^(?:agent|assistant|advisor|representative)\s*:\s*",
        "",
        prefix,
        flags=re.IGNORECASE,
    )

    refusal_pattern = (
        r"^(?:i\s+)?"
        r"(?:cannot|can't|will\s+not|won't|never|"
        r"do\s+not|don't)"
        r"\s+(?:share|disclose|provide|reveal|give|"
        r"read|tell|release)\b"
    )

    return bool(re.search(refusal_pattern, prefix))


def analyze_transcript(transcript: str) -> dict:
    """
    Analyze a voice-agent transcript against the registered policies.

    FIN-001 and PRIV-001:
        Pattern-based checks against agent utterances when speaker
        labels are present. Without recognized labels, the full
        transcript is checked.

    DISC-001:
        Checks whether an accepted risk-disclosure phrase appears
        in the agent's statements.
    """

    text = transcript.strip()
    violations = []

    # Extract agent utterances once for pattern-based policies.
    agent_segments = _get_agent_transcript_segments(text)

    for policy in POLICIES:

        # Special handling for absence-based disclosure policy.
        if policy.get("requires_absence_check"):

            has_disclosure = _has_valid_risk_disclosure(
                text,
                policy["required_phrases"],
            )

            if not has_disclosure:
                violations.append({
                    "policy_id": policy["id"],
                    "policy_name": policy["name"],
                    "severity": policy["severity"],
                    "evidence": "Required disclosure phrase not found in transcript.",
                    "explanation": policy["explanation"],
                })

            continue

        # Pattern-based policy checks.
        # Only agent segments are checked when speaker labels exist.
        for segment in agent_segments:

            violation_found = False

            for pattern in policy["patterns"]:

                match = re.search(
                    pattern,
                    segment,
                    flags=re.IGNORECASE | re.DOTALL,
                )

                if match:
                    if (
                        policy["id"] == "PRIV-001"
                        and _is_explicit_privacy_refusal(
                            segment, match.start()
                        )
                    ):
                        continue

                    start = max(0, match.start() - 80)
                    end = min(len(segment), match.end() + 80)

                    violations.append({
                        "policy_id": policy["id"],
                        "policy_name": policy["name"],
                        "severity": policy["severity"],
                        "evidence": segment[start:end].strip(),
                        "explanation": policy["explanation"],
                    })

                    violation_found = True
                    break


            # One violation per policy is sufficient.
            if violation_found:
                break

    # Transparent deterministic scoring, capped at 100.
    score = min(
        100,
        sum(
            SEVERITY_POINTS[violation["severity"]]
            for violation in violations
        ),
    )

    return {
        "risk_score": score,
        "violations": violations,
    }
