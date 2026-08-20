"""disputeguard: check chargeback dispute evidence before you submit it."""

from disputeguard.core import acheck_evidence, check_evidence
from disputeguard.gate import UnsupportedReasonCodeError
from disputeguard.models import (
    Criterion,
    CriterionResult,
    CriterionStatus,
    DisputeReport,
    JudgeResult,
    ResultSource,
)

__version__ = "0.1.0"

__all__ = [
    "acheck_evidence",
    "check_evidence",
    "Criterion",
    "CriterionResult",
    "CriterionStatus",
    "DisputeReport",
    "JudgeResult",
    "ResultSource",
    "UnsupportedReasonCodeError",
]
