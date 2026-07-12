import pytest
from tools import get_customer_profile, get_credit_risk, get_accounts

def test_profile_found():
    r = get_customer_profile("C-1001")
    assert r["ok"] and r["data"]["customer_id"] == "C-1001"

def test_profile_not_found_is_graceful():
    r = get_customer_profile("C-9999")
    assert not r["ok"] and r["error"] == "NOT_FOUND"

def test_envelope_shape():
    r = get_accounts("C-1001")
    assert set(r) == {"source", "ok", "as_of", "data", "error"}

def test_credit_has_required_fields():
    r = get_credit_risk("C-1001")
    assert {"credit_score", "default_flag", "fraud_score"} <= set(r["data"])