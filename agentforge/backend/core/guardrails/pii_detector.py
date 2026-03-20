import re


PII_PATTERNS = [
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
]


def redact_pii(text: str) -> str:
    out = text
    for pattern in PII_PATTERNS:
        out = pattern.sub("[REDACTED]", out)
    return out
