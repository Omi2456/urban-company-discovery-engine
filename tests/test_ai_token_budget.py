import json
from types import SimpleNamespace

from uc_discovery import ai


def test_detailed_extraction_caps_requested_output_tokens(monkeypatch):
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps({
                "relevance": "relevant",
                "evidence_quote": "Technician arrived late",
            })))],
        )

    client = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create))
    )
    monkeypatch.setattr(ai, "_client", lambda: client)

    result = ai.classify("Technician arrived late after the booking.")
    assert calls
    assert calls[0]["max_tokens"] == 900
    assert calls[0]["response_format"] == {"type": "json_object"}
    assert result["evidence_quote"] == "Technician arrived late"
