from app.services.consensus_service import consensus_service
from app.services.validation_service import validation_service

def test_consensus_service():
    m1 = {"financials": {"total": 1764.0}, "vendor": {"name": "Lakshmi Store"}}
    m2 = {"financials": {"total": 1764.0}, "vendor": {"name": "Lakshmi Store"}}
    m3 = {"financials": {"total": 1769.0}, "vendor": {"name": "Lakshmi Stores"}}

    data, details = consensus_service.calculate_consensus([m1, m2, m3])
    assert data["financials"]["total"] == 1764.0
    assert data["vendor"]["name"] == "Lakshmi Store"
    assert details["overall_agreement_ratio"] > 0.6

def test_validation_service():
    receipt = {
        "vendor": {"gstin": "29ABCDE1234F1Z5"},
        "invoice": {"date": "2026-07-28"},
        "items": [{"name": "Item A", "quantity": 2.0, "unit_price": 10.0, "amount": 20.0}],
        "financials": {"subtotal": 20.0, "discount": 0.0, "cgst": 1.0, "sgst": 1.0, "igst": 0.0, "total": 22.0}
    }
    status, res = validation_service.validate_receipt(receipt)
    assert status == "valid"
    assert res["arithmetic_valid"] is True
    assert res["gstin_format_valid"] is True
