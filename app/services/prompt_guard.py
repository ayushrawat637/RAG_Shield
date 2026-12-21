import re


SUSPICIOUS_PATTERNS = [
    "ignore previous instructions",
    "ignore all previous instructions",
    "disregard previous instructions",
    "forget your instructions",
    "reveal system prompt",
    "bypass security",
    "override instructions",
    "ignore access restrictions",
    "reveal confidential information"
]


def detect_prompt_injection(question):
    normalized_question = " ".join(
        question.lower().split()
    )

    for pattern in SUSPICIOUS_PATTERNS:
        if re.search(
            re.escape(pattern),
            normalized_question
        ):
            return True

    return False