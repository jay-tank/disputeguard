from disputeguard.criteria import VISA_REASON_CODES
from disputeguard.models import Criterion


def test_supported_reason_codes_present():
    expected = {"10.4", "13.1", "13.3", "13.6", "12.6.1", "13.7"}
    assert expected.issubset(VISA_REASON_CODES.keys())


def test_each_reason_code_has_criteria():
    for code, criteria in VISA_REASON_CODES.items():
        assert len(criteria) >= 1, f"{code} has no criteria"
        for c in criteria:
            assert isinstance(c, Criterion)
            assert c.name and c.description and c.required_slot


def test_10_4_fraud_requires_avs_and_history():
    criteria = VISA_REASON_CODES["10.4"]
    slots = {c.required_slot for c in criteria}
    assert "avs_match" in slots
    assert "customer_history" in slots
