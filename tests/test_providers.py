import pytest

from disputeguard.criteria import VISA_REASON_CODES
from disputeguard.models import CriterionStatus
from disputeguard.providers import FakeProvider


def test_fake_provider_returns_scripted_result():
    criterion = VISA_REASON_CODES["10.4"][0]
    provider = FakeProvider(
        script={criterion.name: (CriterionStatus.MET, "looks solid")}
    )
    result = provider.judge(criterion, evidence_text="AVS: full match")
    assert result.status == CriterionStatus.MET
    assert result.reasoning == "looks solid"


def test_fake_provider_defaults_to_partial_when_unscripted():
    criterion = VISA_REASON_CODES["10.4"][1]
    provider = FakeProvider(script={})
    result = provider.judge(criterion, evidence_text="some text")
    assert result.status == CriterionStatus.PARTIAL


@pytest.mark.asyncio
async def test_fake_provider_ajudge_matches_sync():
    criterion = VISA_REASON_CODES["10.4"][0]
    provider = FakeProvider(script={criterion.name: (CriterionStatus.MISSING, "no match")})
    result = await provider.ajudge(criterion, evidence_text="")
    assert result.status == CriterionStatus.MISSING
