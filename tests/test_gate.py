from datetime import date

import pytest

from disputeguard.gate import GateResult, UnsupportedReasonCodeError, run_gate


def test_unsupported_reason_code_raises():
    with pytest.raises(UnsupportedReasonCodeError):
        run_gate(reason_code="99.9", deadline="2099-01-01", evidence={})


def test_expired_deadline_flags_expired():
    result = run_gate(reason_code="10.4", deadline="2000-01-01", evidence={
        "avs_match": "yes",
        "cvv_match": "yes",
        "customer_history": "yes",
    })
    assert result.deadline_expired is True


def test_missing_slot_flagged_missing_and_present_slot_passes_gate():
    result = run_gate(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched", "cvv_match": ""},
    )
    by_slot = {c.required_slot: c for c in result.passed_criteria}
    missing_slots = {name for name in result.missing_criterion_names}
    assert "AVS match" in {c.name for c in result.passed_criteria}
    assert "CVV match" in result.missing_criterion_names
    assert "Customer purchase history" in result.missing_criterion_names


def test_today_helper_is_injectable_for_deterministic_tests():
    result = run_gate(
        reason_code="10.4",
        deadline="2020-01-02",
        evidence={"avs_match": "x", "cvv_match": "x", "customer_history": "x"},
        today=date(2020, 1, 1),
    )
    assert result.deadline_expired is False
