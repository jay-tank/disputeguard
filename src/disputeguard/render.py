"""Human-readable and JSON rendering of a DisputeReport."""
from __future__ import annotations

import json as _json

from disputeguard.models import DisputeReport

_STATUS_ICON = {"met": "✅", "partial": "⚠️", "missing": "❌"}


def to_json(report: DisputeReport) -> str:
    return _json.dumps(
        {
            "verdict": report.verdict,
            "score": report.score,
            "criteria": [
                {
                    "name": c.name,
                    "status": c.status.value,
                    "source": c.source.value,
                    "reasoning": c.reasoning,
                }
                for c in report.criteria
            ],
            "action_items": report.action_items,
        },
        indent=2,
    )


def to_text(report: DisputeReport) -> str:
    lines = [f"Verdict: {report.verdict.upper()} (score: {report.score}/100)", ""]
    for c in report.criteria:
        icon = _STATUS_ICON.get(c.status.value, "?")
        lines.append(f"  {icon} {c.name} [{c.source.value}] — {c.reasoning}")
    if report.action_items:
        lines.append("")
        lines.append("Fix before submitting:")
        for item in report.action_items:
            lines.append(f"  - {item}")
    return "\n".join(lines)
