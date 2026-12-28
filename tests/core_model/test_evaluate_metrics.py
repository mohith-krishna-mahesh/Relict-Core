"""Tests for field-level evaluation metrics in app.core_model.training.evaluate."""

from __future__ import annotations

from app.core_model.training.evaluate import score_prediction


def test_score_prediction_clear_exact_match() -> None:
    expected = {
        "target_phenotypes": ["cold tolerance"],
        "biological_processes": ["thermogenesis"],
        "desired_change": "increase cold tolerance",
        "relevant_concepts": ["brown adipose tissue"],
        "retrieval_targets": ["UCP1"],
        "ambiguity_status": "CLEAR",
    }
    metrics = score_prediction(expected, expected)
    assert metrics["status_match"] is True
    assert metrics["field_f1_mean"] == 1.0
    assert metrics["refusal_fields_empty"] is None


def test_score_prediction_clear_partial_overlap() -> None:
    expected = {
        "target_phenotypes": ["increased genetic diversity"],
        "biological_processes": ["immune response"],
        "desired_change": "increase MHC class II diversity",
        "relevant_concepts": ["MHC class II"],
        "retrieval_targets": ["MHC class II locus"],
        "ambiguity_status": "CLEAR",
    }
    actual = {
        "target_phenotypes": ["genetic diversity"],
        "biological_processes": ["immune resilience"],
        "desired_change": "increase MHC diversity",
        "relevant_concepts": ["MHC"],
        "retrieval_targets": ["MHC locus"],
        "ambiguity_status": "CLEAR",
    }
    metrics = score_prediction(actual, expected)
    assert metrics["status_match"] is True
    assert 0.0 < metrics["field_f1_mean"] < 1.0
    assert metrics["field_f1"]["target_phenotypes"] == 0.8


def test_score_prediction_clarification_required_checks_empty_fields() -> None:
    expected = {
        "target_phenotypes": None,
        "biological_processes": None,
        "desired_change": None,
        "relevant_concepts": None,
        "retrieval_targets": None,
        "ambiguity_status": "CLARIFICATION_REQUIRED",
    }
    clean_refusal = {**expected}
    noisy_refusal = {**expected, "retrieval_targets": ["UCP1"]}

    m_clean = score_prediction(clean_refusal, expected)
    assert m_clean["status_match"] is True
    assert m_clean["refusal_fields_empty"] is True
    assert m_clean["field_f1_mean"] is None

    m_noisy = score_prediction(noisy_refusal, expected)
    assert m_noisy["status_match"] is True
    assert m_noisy["refusal_fields_empty"] is False
