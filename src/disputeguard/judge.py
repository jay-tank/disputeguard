"""Orchestrates the deterministic gate result + LLM provider into per-criterion results."""
from __future__ import annotations

from disputeguard.gate import GateResult
from disputeguard.models import Criterion, CriterionResult, CriterionStatus, ResultSource
from disputeguard.providers import Provider


def _missing_results(gate_result: GateResult) -> list[CriterionResult]:
    """Build MISSING/deterministic results for criteria that failed the structural gate."""
    return [
        CriterionResult(
            name=name,
            status=CriterionStatus.MISSING,
            source=ResultSource.DETERMINISTIC,
            reasoning="Required evidence field is empty.",
        )
        for name in gate_result.missing_criterion_names
    ]


def _rules_only_result(criterion: Criterion) -> CriterionResult:
    """Build the PARTIAL/deterministic result used when no LLM provider is configured."""
    return CriterionResult(
        name=criterion.name,
        status=CriterionStatus.PARTIAL,
        source=ResultSource.DETERMINISTIC,
        reasoning=(
            "Evidence is present but its sufficiency was not judged "
            "(rules-only mode — no LLM provider configured)."
        ),
    )


def run_judgment(
    gate_result: GateResult,
    evidence: dict[str, str],
    provider: Provider | None,
) -> list[CriterionResult]:
    """Produce a CriterionResult for every criterion for this reason code.

    Criteria that failed the structural gate (empty slot) are reported as
    MISSING/deterministic without ever calling the provider. Criteria that
    passed the gate are judged by the provider for content sufficiency — or,
    in rules-only mode (provider is None), reported as PARTIAL/deterministic
    since their sufficiency genuinely cannot be assessed without an LLM.
    """
    results = _missing_results(gate_result)

    for criterion in gate_result.passed_criteria:
        if provider is None:
            results.append(_rules_only_result(criterion))
            continue

        evidence_text = evidence.get(criterion.required_slot, "")
        judge_result = provider.judge(criterion, evidence_text)
        results.append(
            CriterionResult(
                name=criterion.name,
                status=judge_result.status,
                source=ResultSource.LLM,
                reasoning=judge_result.reasoning,
            )
        )

    return results


async def arun_judgment(
    gate_result: GateResult,
    evidence: dict[str, str],
    provider: Provider | None,
) -> list[CriterionResult]:
    """Async counterpart of run_judgment, used by acheck_evidence."""
    results = _missing_results(gate_result)

    for criterion in gate_result.passed_criteria:
        if provider is None:
            results.append(_rules_only_result(criterion))
            continue

        evidence_text = evidence.get(criterion.required_slot, "")
        judge_result = await provider.ajudge(criterion, evidence_text)
        results.append(
            CriterionResult(
                name=criterion.name,
                status=judge_result.status,
                source=ResultSource.LLM,
                reasoning=judge_result.reasoning,
            )
        )

    return results
