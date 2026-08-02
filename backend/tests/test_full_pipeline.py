import pytest
import numpy as np
import cv2
import os
from app.services.preprocessing_service import preprocessing_service
from app.services.difficulty_service import difficulty_service
from app.services.consensus_service import consensus_service
from app.services.confidence_service import confidence_service
from app.services.validation_service import validation_service
from app.services.second_pass_service import second_pass_service

def test_preprocessing_and_perspective():
    img = np.ones((500, 400, 3), dtype=np.uint8) * 240
    cv2.rectangle(img, (20, 20), (380, 480), (0, 0, 0), -1)
    
    warped, applied = preprocessing_service._correct_perspective(img)
    assert warped is not None
    assert isinstance(applied, bool)

def test_difficulty_analysis(tmp_path):
    img_path = str(tmp_path / "test_img.jpg")
    img = np.random.randint(0, 256, (800, 600, 3), dtype=np.uint8)
    cv2.imwrite(img_path, img)

    q_score, difficulty, metrics = difficulty_service.analyze_difficulty(img_path)
    assert 0.0 <= q_score <= 1.0
    assert difficulty in ["easy", "medium", "hard"]
    assert "resolution_score" in metrics
    assert "classification" in metrics

def test_financial_validation():
    receipt_data = {
        "vendor": {"name": "Test Store", "gstin": "29AZZPV1234K1Z8"},
        "invoice": {"date": "2026-07-29"},
        "items": [
            {"name": "Item 1", "quantity": 2.0, "unit_price": 50.0, "amount": 100.0},
            {"name": "Item 2", "quantity": 1.0, "unit_price": 450.0, "amount": 450.0}
        ],
        "financials": {
            "subtotal": 550.0,
            "discount": 0.0,
            "cgst": 13.75,
            "sgst": 13.75,
            "total": 577.5
        }
    }
    status, results = validation_service.validate_receipt(receipt_data)
    assert status in ["valid", "warnings", "invalid"]
    assert results["items_valid"] is True
    assert results["subtotal_valid"] is True
    assert results["grand_total_valid"] is True

def test_field_level_confidence():
    consensus_details = {"overall_agreement_ratio": 0.95, "field_agreements": {}}
    validation_results = {"arithmetic_valid": True, "date_valid": True, "gstin_format_valid": True}
    receipt_data = {
        "vendor": {"name": "Test Store", "gstin": "29AZZPV1234K1Z8"},
        "invoice": {"date": "2026-07-29"},
        "financials": {"total": 577.5}
    }
    score, level, field_conf, signals, review_fields = confidence_service.calculate_confidence(
        consensus_details, 0.90, validation_results, receipt_data
    )
    assert 0.0 <= score <= 1.0
    assert level in ["HIGH", "MEDIUM", "LOW"]
    assert "vendor.name" in field_conf
    assert "financials.total" in field_conf
    assert "completeness" in signals

def test_second_pass_header_problem_identification():
    data = {
        "vendor": {"name": "Test", "gstin": None},
        "invoice": {"number": None, "date": "2026-07-29"},
        "financials": {"total": 500.0}
    }
    details = {"field_agreements": {}}
    val = {"grand_total_valid": False, "subtotal_valid": False}

    problems = second_pass_service._identify_header_total_problems(data, details, val)
    assert len(problems) > 0
    assert any(p["field_path"] == "vendor.gstin" for p in problems)
