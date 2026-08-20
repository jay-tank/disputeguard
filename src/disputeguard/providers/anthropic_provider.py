"""Anthropic-backed Provider. Requires `pip install disputeguard[anthropic]`."""
from __future__ import annotations

import json
import re

from disputeguard.models import Criterion, CriterionStatus, JudgeResult
from disputeguard.providers.openai_provider import _build_user_prompt, _SYSTEM_PROMPT

_JSON_BLOCK = re.compile(r"\{.*\}", re.DOTALL)


def _parse_response(content: str) -> JudgeResult:
    match = _JSON_BLOCK.search(content)
    data = json.loads(match.group(0) if match else content)
    return JudgeResult(status=CriterionStatus(data["status"]), reasoning=data["reasoning"])


class AnthropicProvider:
    def __init__(self, api_key: str | None = None, model: str = "claude-haiku-4-5-20251001"):
        from anthropic import Anthropic, AsyncAnthropic

        self._client = Anthropic(api_key=api_key)
        self._async_client = AsyncAnthropic(api_key=api_key)
        self._model = model

    def judge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        response = self._client.messages.create(
            model=self._model,
            max_tokens=200,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": _build_user_prompt(criterion, evidence_text)}],
        )
        return _parse_response(response.content[0].text)

    async def ajudge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        response = await self._async_client.messages.create(
            model=self._model,
            max_tokens=200,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": _build_user_prompt(criterion, evidence_text)}],
        )
        return _parse_response(response.content[0].text)
