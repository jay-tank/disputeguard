"""Core data types shared across disputeguard's layers."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class CriterionStatus(str, Enum):
    MET = "met"
    PARTIAL = "partial"
    MISSING = "missing"


class ResultSource(str, Enum):
    DETERMINISTIC = "deterministic"
    LLM = "llm"


@dataclass(frozen=True)
class Criterion:
    """One thing a piece of evidence must demonstrate for a reason code."""

    name: str
    description: str
    required_slot: str


@dataclass(frozen=True)
class JudgeResult:
    """What an LLM provider returns when asked to judge one criterion."""

    status: CriterionStatus
    reasoning: str


@dataclass(frozen=True)
class CriterionResult:
    """The final, reportable outcome for one criterion."""

    name: str
    status: CriterionStatus
    source: ResultSource
    reasoning: str


@dataclass(frozen=True)
class DisputeReport:
    """The full result of checking an evidence bundle."""

    verdict: str  # "ready" | "weak" | "missing-required"
    score: int  # 0-100
    criteria: list[CriterionResult] = field(default_factory=list)
    action_items: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        from disputeguard.render import to_json

        return to_json(self)
