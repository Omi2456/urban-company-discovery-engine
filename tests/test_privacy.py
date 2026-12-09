from uc_discovery.privacy import redact_pii


def test_redact_pii_masks_contact_details_and_urls():
    text = "Call me at 9876543210 or +91 9988776655, email test@example.com, https://example.com/x"
    redacted = redact_pii(text)
    assert "9876543210" not in redacted
    assert "9988776655" not in redacted
    assert "test@example.com" not in redacted
    assert "https://example.com" not in redacted
    assert "[PHONE]" in redacted
    assert "[EMAIL]" in redacted
    assert "[URL]" in redacted


def test_redact_pii_masks_long_numeric_identifiers():
    redacted = redact_pii("Reference number 123456789012")
    assert "123456789012" not in redacted
    assert "[ID_NUMBER]" in redacted



def test_redact_pii_masks_names_in_common_contexts():
    redacted = redact_pii(
        "Complaint against Rishabh Kumar. I spoke to Rashid Mulani. "
        "Urban Company customer service."
    )
    assert "Rishabh Kumar" not in redacted
    assert "Rashid Mulani" not in redacted
    assert "Urban Company" in redacted
    assert redacted.count("[PERSON]") == 2


def test_recursive_public_redaction_drops_raw_model_payloads():
    from uc_discovery.privacy import redact_nested_pii

    safe = redact_nested_pii({
        "category": "cleaning",
        "evidence_quote": "Call me at 9876543210",
        "__raw_model_output": '{"private": "do not publish"}',
        "screening": {"reason": "Email me at person@example.com"},
    })
    assert "__raw_model_output" not in safe
    assert "9876543210" not in safe["evidence_quote"]
    assert "person@example.com" not in safe["screening"]["reason"]
