import pytest

from disputeguard.gate import run_gate
from disputeguard.judge import arun_judgment, run_judgment
from disputeguard.models import CriterionStatus, ResultSource
from disputeguard.providers import FakeProvider


def test_missing_slot_criteria_are_deterministic_never_llm():
    gate_result = run_gate(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched"},  # cvv_match, customer_history missing
    )
    provider = FakeProvider(script={})
    results = run_judgment(gate_result, evidence={"avs_match": "matched"}, provider=provider)

    missing = {r.name: r for r in results if r.status == CriterionStatus.MISSING}
    assert "CVV match" in missing
    assert missing["CVV match"].source == ResultSource.DETERMINISTIC


def test_present_slot_criteria_go_through_llm():
    gate_result = run_gate(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched"},
    )
    provider = FakeProvider(script={"AVS match": (CriterionStatus.MET, "clear full match")})
    results = run_judgment(gate_result, evidence={"avs_match": "matched"}, provider=provider)

    avs_result = next(r for r in results if r.name == "AVS match")
    assert avs_result.status == CriterionStatus.MET
    assert avs_result.source == ResultSource.LLM
    assert avs_result.reasoning == "clear full match"


def test_no_provider_means_llm_criteria_stay_partial_rules_only():
    gate_result = run_gate(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched"},
    )
    results = run_judgment(gate_result, evidence={"avs_match": "matched"}, provider=None)

    avs_result = next(r for r in results if r.name == "AVS match")
    assert avs_result.status == CriterionStatus.PARTIAL
    assert avs_result.source == ResultSource.DETERMINISTIC
    assert "rules-only" in avs_result.reasoning.lower()


@pytest.mark.asyncio
async def test_async_missing_slot_criteria_are_deterministic_never_llm():
    gate_result = run_gate(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched"},  # cvv_match, customer_history missing
    )
    provider = FakeProvider(script={})
    results = await arun_judgment(gate_result, evidence={"avs_match": "matched"}, provider=provider)

    missing = {r.name: r for r in results if r.status == CriterionStatus.MISSING}
    assert "CVV match" in missing
    assert missing["CVV match"].source == ResultSource.DETERMINISTIC


@pytest.mark.asyncio
async def test_async_present_slot_criteria_go_through_llm():
    gate_result = run_gate(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched"},
    )
    provider = FakeProvider(script={"AVS match": (CriterionStatus.MET, "clear full match")})
    results = await arun_judgment(gate_result, evidence={"avs_match": "matched"}, provider=provider)

    avs_result = next(r for r in results if r.name == "AVS match")
    assert avs_result.status == CriterionStatus.MET
    assert avs_result.source == ResultSource.LLM
    assert avs_result.reasoning == "clear full match"


@pytest.mark.asyncio
async def test_async_no_provider_means_llm_criteria_stay_partial_rules_only():
    gate_result = run_gate(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched"},
    )
    results = await arun_judgment(gate_result, evidence={"avs_match": "matched"}, provider=None)

    avs_result = next(r for r in results if r.name == "AVS match")
    assert avs_result.status == CriterionStatus.PARTIAL
    assert avs_result.source == ResultSource.DETERMINISTIC
    assert "rules-only" in avs_result.reasoning.lower()
