"""The Provider protocol every LLM backend (and the test fake) implements."""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from disputeguard.models import Criterion, CriterionStatus, JudgeResult


@runtime_checkable
class Provider(Protocol):
    """Judges whether a piece of evidence text satisfies one criterion."""

    def judge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        ...

    async def ajudge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        ...


class FakeProvider:
    """Deterministic, scripted provider for tests — no network calls, ever.

    `script` maps a criterion name to a (status, reasoning) tuple. Any
    criterion not in the script defaults to PARTIAL with a generic reasoning
    string, so tests can focus only on the criteria they care about.
    """

    def __init__(self, script: dict[str, tuple[CriterionStatus, str]]):
        self._script = script

    def judge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        if criterion.name in self._script:
            status, reasoning = self._script[criterion.name]
            return JudgeResult(status=status, reasoning=reasoning)
        return JudgeResult(
            status=CriterionStatus.PARTIAL,
            reasoning="No script entry for this criterion (FakeProvider default).",
        )

    async def ajudge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        return self.judge(criterion, evidence_text)
