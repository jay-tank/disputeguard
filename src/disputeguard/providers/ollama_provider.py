"""Ollama-backed Provider — free, local, no API key. Requires a running
`ollama serve` and a pulled model (default: llama3.1)."""
from __future__ import annotations

import json
import re

import httpx

from disputeguard.models import Criterion, CriterionStatus, JudgeResult
from disputeguard.providers.openai_provider import _build_user_prompt, _SYSTEM_PROMPT

_JSON_BLOCK = re.compile(r"\{.*\}", re.DOTALL)


def _parse_response(content: str) -> JudgeResult:
    match = _JSON_BLOCK.search(content)
    data = json.loads(match.group(0) if match else content)
    return JudgeResult(status=CriterionStatus(data["status"]), reasoning=data["reasoning"])


class OllamaProvider:
    def __init__(self, model: str = "llama3.1", base_url: str = "http://localhost:11434"):
        self._model = model
        self._base_url = base_url.rstrip("/")

    def _payload(self, criterion: Criterion, evidence_text: str) -> dict:
        return {
            "model": self._model,
            "prompt": f"{_SYSTEM_PROMPT}\n\n{_build_user_prompt(criterion, evidence_text)}",
            "stream": False,
            "format": "json",
        }

    def judge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        response = httpx.post(
            f"{self._base_url}/api/generate", json=self._payload(criterion, evidence_text), timeout=60
        )
        response.raise_for_status()
        return _parse_response(response.json()["response"])

    async def ajudge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{self._base_url}/api/generate", json=self._payload(criterion, evidence_text)
            )
            response.raise_for_status()
            return _parse_response(response.json()["response"])
