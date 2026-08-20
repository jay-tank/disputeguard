"""Deterministic, no-LLM structural checks: reason code, deadline, slot presence."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from disputeguard.criteria import VISA_REASON_CODES
from disputeguard.models import Criterion


class UnsupportedReasonCodeError(ValueError):
    """Raised when the reason code isn't one of the supported v0.1 codes."""


@dataclass(frozen=True)
class GateResult:
    reason_code: str
    deadline_expired: bool
    passed_criteria: list[Criterion] = field(default_factory=list)
    missing_criterion_names: list[str] = field(default_factory=list)


def _is_slot_empty(evidence: dict[str, str], slot: str) -> bool:
    value = evidence.get(slot, "")
    return not value or not value.strip()


def run_gate(
    *,
    reason_code: str,
    deadline: str,
    evidence: dict[str, str],
    today: date | None = None,
) -> GateResult:
    """Run the deterministic structural gate.

    Raises UnsupportedReasonCodeError if the reason code isn't supported.
    Every criterion whose evidence slot is empty is reported as missing and
    never reaches the LLM judgment layer; every criterion whose slot has
    content passes the gate and is a candidate for LLM judgment.
    """
    if reason_code not in VISA_REASON_CODES:
        raise UnsupportedReasonCodeError(
            f"Reason code {reason_code!r} is not supported in v0.1. "
            f"Supported codes: {sorted(VISA_REASON_CODES)}"
        )

    deadline_date = datetime.strptime(deadline, "%Y-%m-%d").date()
    current_date = today if today is not None else date.today()
    deadline_expired = current_date > deadline_date

    passed: list[Criterion] = []
    missing: list[str] = []
    for criterion in VISA_REASON_CODES[reason_code]:
        if _is_slot_empty(evidence, criterion.required_slot):
            missing.append(criterion.name)
        else:
            passed.append(criterion)

    return GateResult(
        reason_code=reason_code,
        deadline_expired=deadline_expired,
        passed_criteria=passed,
        missing_criterion_names=missing,
    )
