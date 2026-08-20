"""Public API: check_evidence() and acheck_evidence()."""
from __future__ import annotations

from disputeguard.gate import run_gate
from disputeguard.judge import arun_judgment, run_judgment
from disputeguard.models import CriterionResult, CriterionStatus, DisputeReport
from disputeguard.providers import Provider

_STATUS_POINTS = {
    CriterionStatus.MET: 1.0,
    CriterionStatus.PARTIAL: 0.5,
    CriterionStatus.MISSING: 0.0,
}


def _score(results: list[CriterionResult]) -> int:
    if not results:
        return 0
    total = sum(_STATUS_POINTS[r.status] for r in results)
    return round((total / len(results)) * 100)


def _verdict(results: list[CriterionResult], deadline_expired: bool) -> str:
    if deadline_expired:
        return "missing-required"
    if any(r.status == CriterionStatus.MISSING for r in results):
        return "missing-required"
    if any(r.status == CriterionStatus.PARTIAL for r in results):
        return "weak"
    return "ready"


def _action_items(results: list[CriterionResult], deadline_expired: bool) -> list[str]:
    items = []
    if deadline_expired:
        items.append("The representment deadline has passed — this dispute can no longer be won on the merits.")
    for r in results:
        if r.status == CriterionStatus.MISSING:
            items.append(f"Add evidence for '{r.name}' — field is empty.")
        elif r.status == CriterionStatus.PARTIAL:
            items.append(f"Strengthen evidence for '{r.name}' — {r.reasoning}")
    return items


def check_evidence(
    *,
    reason_code: str,
    deadline: str,
    evidence: dict[str, str],
    provider: Provider | None = None,
) -> DisputeReport:
    """Check a dispute-evidence bundle against Visa's requirements for `reason_code`.

    Pass `provider=None` for rules-only mode (no LLM call, no API key needed) —
    every criterion whose evidence slot has content is reported PARTIAL, since
    its actual sufficiency can't be judged without an LLM.
    """
    gate_result = run_gate(reason_code=reason_code, deadline=deadline, evidence=evidence)
    results = run_judgment(gate_result, evidence=evidence, provider=provider)
    return DisputeReport(
        verdict=_verdict(results, gate_result.deadline_expired),
        score=_score(results),
        criteria=results,
        action_items=_action_items(results, gate_result.deadline_expired),
    )


async def acheck_evidence(
    *,
    reason_code: str,
    deadline: str,
    evidence: dict[str, str],
    provider: Provider | None = None,
) -> DisputeReport:
    """Async counterpart of check_evidence — same behavior, awaits the provider."""
    gate_result = run_gate(reason_code=reason_code, deadline=deadline, evidence=evidence)
    results = await arun_judgment(gate_result, evidence=evidence, provider=provider)
    return DisputeReport(
        verdict=_verdict(results, gate_result.deadline_expired),
        score=_score(results),
        criteria=results,
        action_items=_action_items(results, gate_result.deadline_expired),
    )
