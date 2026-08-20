import os

import pytest

from disputeguard.criteria import VISA_REASON_CODES

pytestmark = pytest.mark.skipif(
    not os.environ.get("ANTHROPIC_API_KEY"), reason="requires ANTHROPIC_API_KEY"
)


def test_anthropic_provider_judges_clear_match():
    from disputeguard.providers.anthropic_provider import AnthropicProvider

    provider = AnthropicProvider()
    criterion = VISA_REASON_CODES["10.4"][0]
    result = provider.judge(criterion, evidence_text="AVS check returned a full match (Y/Y).")
    assert result.status.value in {"met", "partial"}
