"""Conservative PII redaction for small human-annotation exports.

This is a best-effort filter, not a guarantee of complete anonymisation. Raw
research data is never exported to the public repository.
"""
import re

_PATTERNS = [
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"), "[EMAIL]"),
    (re.compile(r"(?i)\bhttps?://\S+|\bwww\.\S+"), "[URL]"),
    (re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)"), "[PHONE]"),
    (re.compile(r"(?<!\d)\d{12}(?!\d)"), "[ID_NUMBER]"),
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\b"), "[CONTACT]"),
]


def redact_pii(value: str) -> str:
    text = str(value or "")
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text
