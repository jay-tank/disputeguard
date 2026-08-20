"""Example: check dispute evidence inside a FastAPI webhook handler.

Run: pip install disputeguard fastapi uvicorn
     uvicorn examples.fastapi_webhook:app --reload
"""
from fastapi import FastAPI
from pydantic import BaseModel

from disputeguard import check_evidence

app = FastAPI()


class DisputeIntake(BaseModel):
    reason_code: str
    deadline: str
    evidence: dict[str, str]


@app.post("/disputes/precheck")
def precheck_dispute(payload: DisputeIntake):
    """Called when a dispute-evidence bundle is assembled, before submission."""
    report = check_evidence(
        reason_code=payload.reason_code,
        deadline=payload.deadline,
        evidence=payload.evidence,
        provider=None,  # swap in OpenAIProvider()/AnthropicProvider() for content judgment
    )
    return {
        "verdict": report.verdict,
        "score": report.score,
        "action_items": report.action_items,
    }
