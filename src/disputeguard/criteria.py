"""Paraphrased Visa evidence-requirement checklists, by reason code.

These are original summaries built from publicly available dispute-guide
descriptions of what each reason code's compelling evidence should
demonstrate. This is deliberately NOT verbatim Visa rulebook text, which is
proprietary. Covers the top 5-6 reason codes by dispute volume for v0.1.
"""
from __future__ import annotations

from disputeguard.models import Criterion

VISA_REASON_CODES: dict[str, list[Criterion]] = {
    "10.4": [  # Other Fraud - Card-Absent Environment
        Criterion(
            name="AVS match",
            description=(
                "Evidence that the billing address provided at checkout "
                "matched the cardholder's address on file (AVS full match)."
            ),
            required_slot="avs_match",
        ),
        Criterion(
            name="CVV match",
            description="Evidence that the card's CVV was verified and matched at time of sale.",
            required_slot="cvv_match",
        ),
        Criterion(
            name="Customer purchase history",
            description=(
                "Evidence of a prior legitimate purchase history from the same "
                "customer/device/shipping address, suggesting this is not first-party fraud."
            ),
            required_slot="customer_history",
        ),
    ],
    "13.1": [  # Merchandise/Services Not Received
        Criterion(
            name="Proof of delivery",
            description=(
                "Evidence the merchandise was delivered to the cardholder's "
                "address, ideally with a signature or delivery confirmation."
            ),
            required_slot="proof_of_delivery",
        ),
        Criterion(
            name="Customer communication",
            description=(
                "Any correspondence with the customer acknowledging receipt, "
                "or a stated delivery timeline that has not yet lapsed."
            ),
            required_slot="customer_communication",
        ),
    ],
    "13.3": [  # Not as Described / Defective
        Criterion(
            name="Product description match",
            description=(
                "Evidence that the item description/listing matched what was "
                "shipped (e.g. order confirmation, product listing text/photos)."
            ),
            required_slot="listing_evidence",
        ),
        Criterion(
            name="Return policy disclosure",
            description="Evidence the merchant's return/refund policy was disclosed at time of sale.",
            required_slot="policy_disclosure",
        ),
    ],
    "13.6": [  # Credit Not Processed
        Criterion(
            name="Refund policy disclosure",
            description="Evidence of the disclosed refund policy the customer agreed to.",
            required_slot="policy_disclosure",
        ),
        Criterion(
            name="Proof no refund was owed, or refund already issued",
            description=(
                "Evidence that a refund was already issued (with date/amount), "
                "or that the transaction did not qualify for one under the disclosed policy."
            ),
            required_slot="refund_evidence",
        ),
    ],
    "12.6.1": [  # Duplicate Processing
        Criterion(
            name="Distinct transaction evidence",
            description=(
                "Evidence the two charges in question were for distinct orders/services, "
                "not the same transaction processed twice (e.g. separate order IDs, timestamps, items)."
            ),
            required_slot="transaction_distinction",
        ),
    ],
    "13.7": [  # Cancelled Merchandise/Services
        Criterion(
            name="Cancellation policy disclosure",
            description="Evidence the cancellation policy and any applicable fees were disclosed at time of sale.",
            required_slot="policy_disclosure",
        ),
        Criterion(
            name="Proof of non-cancellation or valid fee",
            description=(
                "Evidence the customer did not cancel within the allowed window, "
                "or that the fee charged was consistent with the disclosed policy."
            ),
            required_slot="cancellation_evidence",
        ),
    ],
}
