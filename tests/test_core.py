import pytest

from disputeguard.core import acheck_evidence, check_evidence
from disputeguard.gate import UnsupportedReasonCodeError
from disputeguard.models import CriterionStatus
from disputeguard.providers import FakeProvider


def _full_evidence():
    return {"avs_match": "matched", "cvv_match": "matched", "customer_history": "3 prior orders"}


def test_all_met_gives_ready_verdict_and_full_score():
    provider = FakeProvider(
        script={
            "AVS match": (CriterionStatus.MET, "full match"),
            "CVV match": (CriterionStatus.MET, "full match"),
            "Customer purchase history": (CriterionStatus.MET, "3 prior legitimate orders"),
        }
    )
    report = check_evidence(
        reason_code="10.4", deadline="2099-01-01", evidence=_full_evidence(), provider=provider
    )
    assert report.verdict == "ready"
    assert report.score == 100
    assert report.action_items == []


def test_any_missing_slot_gives_missing_required_verdict():
    report = check_evidence(
        reason_code="10.4",
        deadline="2099-01-01",
        evidence={"avs_match": "matched"},  # cvv/history empty
        provider=None,
    )
    assert report.verdict == "missing-required"
    assert any("CVV match" in item for item in report.action_items)


def test_partial_only_no_missing_gives_weak_verdict():
    provider = FakeProvider(
        script={
            "AVS match": (CriterionStatus.PARTIAL, "ambiguous"),
            "CVV match": (CriterionStatus.PARTIAL, "ambiguous"),
            "Customer purchase history": (CriterionStatus.PARTIAL, "ambiguous"),
        }
    )
    report = check_evidence(
        reason_code="10.4", deadline="2099-01-01", evidence=_full_evidence(), provider=provider
    )
    assert report.verdict == "weak"
    assert 0 < report.score < 100


def test_unsupported_reason_code_propagates():
    with pytest.raises(UnsupportedReasonCodeError):
        check_evidence(reason_code="1.2.3", deadline="2099-01-01", evidence={})


def test_expired_deadline_forces_missing_required_regardless_of_criteria():
    provider = FakeProvider(script={"AVS match": (CriterionStatus.MET, "full match")})
    report = check_evidence(
        reason_code="10.4", deadline="2000-01-01", evidence=_full_evidence(), provider=provider
    )
    assert report.verdict == "missing-required"
    assert any("deadline" in item.lower() for item in report.action_items)


@pytest.mark.asyncio
async def test_acheck_evidence_matches_sync_behavior():
    provider = FakeProvider(
        script={
            "AVS match": (CriterionStatus.MET, "full match"),
            "CVV match": (CriterionStatus.MET, "full match"),
            "Customer purchase history": (CriterionStatus.MET, "3 prior orders"),
        }
    )
    report = await acheck_evidence(
        reason_code="10.4", deadline="2099-01-01", evidence=_full_evidence(), provider=provider
    )
    assert report.verdict == "ready"
    assert report.score == 100
