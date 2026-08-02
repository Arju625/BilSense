import pytest
from app.utils.normalization import normalize_amount, normalize_date, normalize_gstin

def test_normalize_amount():
    assert normalize_amount("₹1,500.50") == 1500.50
    assert normalize_amount("Rs. 1500/-") == 1500.00
    assert normalize_amount("INR 1200.0") == 1200.00
    assert normalize_amount(None) is None

def test_normalize_date():
    assert normalize_date("28/07/26") == "2026-07-28"
    assert normalize_date("28-07-2026") == "2026-07-28"
    assert normalize_date("2026-07-28") == "2026-07-28"

def test_normalize_gstin():
    assert normalize_gstin("29abcde1234f1z5") == "29ABCDE1234F1Z5"
