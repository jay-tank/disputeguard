import os

import pytest

from disputeguard.criteria import VISA_REASON_CODES

pytestmark = pytest.mark.skipif(
    not os.environ.get("OPENAI_API_KEY"), reason="requires OPENAI_API_KEY"
)


def test_openai_provider_judges_clear_match():
    from disputeguard.providers.openai_provider import OpenAIProvider

    provider = OpenAIProvider()
    criterion = VISA_REASON_CODES["10.4"][0]  # AVS match
    result = provider.judge(criterion, evidence_text="AVS check returned a full match (Y/Y).")
    assert result.status.value in {"met", "partial"}
