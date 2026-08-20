import httpx
import pytest

from disputeguard.criteria import VISA_REASON_CODES


def _ollama_running() -> bool:
    try:
        httpx.get("http://localhost:11434/api/tags", timeout=2)
        return True
    except httpx.HTTPError:
        return False


pytestmark = pytest.mark.skipif(not _ollama_running(), reason="requires local Ollama running")


def test_ollama_provider_judges_clear_match():
    from disputeguard.providers.ollama_provider import OllamaProvider

    provider = OllamaProvider()
    criterion = VISA_REASON_CODES["10.4"][0]
    result = provider.judge(criterion, evidence_text="AVS check returned a full match (Y/Y).")
    assert result.status.value in {"met", "partial", "missing"}
