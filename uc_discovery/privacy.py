"""Conservative PII redaction for small human-annotation exports.

This is a best-effort filter, not a guarantee of complete anonymisation. Raw
research data is never exported to the public repository.
"""
import re

_KNOWN_NON_PERSON_PHRASES = {
    "urban company", "native water purifier", "facial facial",
    "excellent excellent", "fraud one", "need fabrication", "plumber he",
}
_NAME_CONTEXT = re.compile(
    r"\b((?i:complaint against|against|with|the|by|called|contacted|spoke to|talked to|"
    r"technician|professional|agent|executive))\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})"
)
_LEADING_NAME = re.compile(
    r"^([A-Z][a-z]+\s+[A-Z][a-z]+)(?=\s+(?:thank|thanks|called|is|was|has|said)\b)"
)
_PATTERNS = [
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"), "[EMAIL]"),
    (re.compile(r"(?i)\bhttps?://\S+|\bwww\.\S+"), "[URL]"),
    (re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)"), "[PHONE]"),
    (re.compile(r"(?<!\d)\d{12}(?!\d)"), "[ID_NUMBER]"),
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\b"), "[CONTACT]"),
]


def _redact_contextual_names(text: str) -> str:
    def replace(match):
        phrase, candidate = match.group(1), match.group(2)
        if candidate.casefold() in _KNOWN_NON_PERSON_PHRASES:
            return match.group(0)
        return phrase + " [PERSON]"
    text = _NAME_CONTEXT.sub(replace, text)
    return _LEADING_NAME.sub("[PERSON]", text)


def redact_pii(value: str) -> str:
    text = str(value or "")
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return _redact_contextual_names(text)


def redact_nested_pii(value):
    """Recursively remove raw model payloads and best-effort redact public labels."""
    if isinstance(value, dict):
        return {
            str(key): redact_nested_pii(item)
            for key, item in value.items()
            if key != "__raw_model_output"
        }
    if isinstance(value, list):
        return [redact_nested_pii(item) for item in value]
    if isinstance(value, str):
        return redact_pii(value)
    return value
