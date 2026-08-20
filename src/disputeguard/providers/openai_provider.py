"""OpenAI-backed Provider. Requires `pip install disputeguard[openai]`."""
from __future__ import annotations

import json

from disputeguard.models import Criterion, CriterionStatus, JudgeResult

_SYSTEM_PROMPT = (
    "You are judging whether a piece of evidence satisfies a specific "
    "requirement for a credit-card chargeback dispute. Respond ONLY with a "
    'JSON object: {"status": "met" | "partial" | "missing", "reasoning": "<one sentence>"}. '
    '"met" means the evidence clearly and fully satisfies the requirement. '
    '"partial" means it is related but incomplete or ambiguous. '
    '"missing" means the evidence does not address the requirement at all.'
)


def _build_user_prompt(criterion: Criterion, evidence_text: str) -> str:
    return (
        f"Requirement: {criterion.description}\n\n"
        f"Evidence provided:\n{evidence_text}\n\n"
        "Judge whether this evidence satisfies the requirement."
    )


def _parse_response(content: str) -> JudgeResult:
    data = json.loads(content)
    return JudgeResult(status=CriterionStatus(data["status"]), reasoning=data["reasoning"])


class OpenAIProvider:
    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini"):
        from openai import AsyncOpenAI, OpenAI

        self._client = OpenAI(api_key=api_key)
        self._async_client = AsyncOpenAI(api_key=api_key)
        self._model = model

    def judge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        response = self._client.chat.completions.create(
            model=self._model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_prompt(criterion, evidence_text)},
            ],
        )
        return _parse_response(response.choices[0].message.content)

    async def ajudge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        response = await self._async_client.chat.completions.create(
            model=self._model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_prompt(criterion, evidence_text)},
            ],
        )
        return _parse_response(response.choices[0].message.content)
