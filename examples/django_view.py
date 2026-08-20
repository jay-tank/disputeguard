"""Example: check dispute evidence inside a Django view.

Wire this into urls.py as a normal function-based view.
"""
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from disputeguard import check_evidence


@csrf_exempt
def precheck_dispute(request):
    payload = json.loads(request.body)
    report = check_evidence(
        reason_code=payload["reason_code"],
        deadline=payload["deadline"],
        evidence=payload["evidence"],
        provider=None,  # swap in OpenAIProvider()/AnthropicProvider() for content judgment
    )
    return JsonResponse(
        {"verdict": report.verdict, "score": report.score, "action_items": report.action_items}
    )
