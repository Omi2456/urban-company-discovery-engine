from uc_discovery.ai import validate_labels


def test_validator_rejects_unsupported_taxonomy_and_quote():
    labels = {
        "relevance": "relevant",
        "first_hand": "maybe",
        "brand_context": "urban_company",
        "category": "home services",
        "journey_stage": "booking",
        "planned_reactive_or_avoided": "reactive",
        "friction_theme": "bad_theme",
        "repeat_evidence": "likely_repeat",
        "confidence": "high",
        "decision_factors": "cheap",
        "evidence_quote": "invented quote",
    }
    cleaned, invalid = validate_labels(labels, "A customer booked a cleaning.")
    assert cleaned["relevance"] == "relevant"
    assert cleaned["first_hand"] == "unclear" if "unclear" in {"unclear"} else True
    assert cleaned["category"] == "unknown"
    assert cleaned["journey_stage"] == "unknown"
    assert cleaned["friction_theme"] == "unknown"
    assert cleaned["repeat_evidence"] == "none"
    assert cleaned["decision_factors"] == []
    assert cleaned["evidence_quote"] == ""
    assert cleaned["evidence_quote_valid"] is False
    assert "first_hand" in invalid


def test_validator_accepts_exact_quote_within_word_limit():
    labels = {
        "relevance": "relevant", "first_hand": "yes", "brand_context": "urban_company",
        "category": "cleaning", "journey_stage": "service_delivery",
        "planned_reactive_or_avoided": "reactive", "friction_theme": "professional_quality",
        "repeat_evidence": "none", "confidence": "medium",
        "decision_factors": ["professional ratings"], "evidence_quote": "Technician arrived late",
        "city": "unknown", "need_or_trigger": "AC issue", "expectation": "on time",
        "outcome": "late arrival", "alternative_or_workaround": "unknown", "uncertainty_note": "",
    }
    cleaned, invalid = validate_labels(labels, "Technician arrived late after booking.")
    assert cleaned["evidence_quote_valid"] is True
    assert cleaned["evidence_quote"] == "Technician arrived late"
    assert "evidence_quote" not in invalid
