from typing import Dict, Any, Tuple, List

class ConfidenceService:
    def __init__(
        self,
        weight_agreement: float = 0.30,
        weight_completeness: float = 0.25,
        weight_quality: float = 0.15,
        weight_format: float = 0.15,
        weight_arithmetic: float = 0.15,
        high_threshold: float = 0.85,
        medium_threshold: float = 0.65
    ):
        self.w_agreement = weight_agreement
        self.w_completeness = weight_completeness
        self.w_quality = weight_quality
        self.w_format = weight_format
        self.w_arithmetic = weight_arithmetic
        self.high_threshold = high_threshold
        self.medium_threshold = medium_threshold

    def calculate_confidence(
        self,
        consensus_details: Dict[str, Any],
        quality_score: float,
        validation_results: Dict[str, Any],
        receipt_data: Dict[str, Any]
    ) -> Tuple[float, str, Dict[str, Any], Dict[str, Any], List[str]]:
        """
        Comprehensive Accuracy, Completeness, and Confidence Engine.
        STRICT RULE: Agreement on null is NOT high confidence.
        Separates model_agreement from extraction_confidence.
        Returns:
          (extraction_confidence, confidence_level, field_confidence_map, accuracy_signals, fields_needing_review)
        """
        field_agreements = consensus_details.get("field_agreements", {})
        q_score = quality_score if quality_score is not None else 0.75
        arithmetic_valid = validation_results.get("arithmetic_valid", True)
        gstin_valid = validation_results.get("gstin_format_valid", True)
        date_valid = validation_results.get("date_valid", True)

        field_confidence = {}
        fields_needing_review = []

        vendor = receipt_data.get("vendor", {}) or {}
        invoice = receipt_data.get("invoice", {}) or {}
        financials = receipt_data.get("financials", {}) or {}
        items = receipt_data.get("items", []) or []

        # 1. Measure Completeness Score
        required_field_checks = [
            ("vendor.name", vendor.get("name")),
            ("vendor.gstin", vendor.get("gstin")),
            ("invoice.number", invoice.get("number")),
            ("invoice.date", invoice.get("date")),
            ("financials.subtotal", financials.get("subtotal")),
            ("financials.total", financials.get("total")),
        ]

        if items:
            for idx, item in enumerate(items):
                required_field_checks.append((f"items[{idx}].name", item.get("name")))
                required_field_checks.append((f"items[{idx}].quantity", item.get("quantity")))
                required_field_checks.append((f"items[{idx}].unit_price", item.get("unit_price")))
                required_field_checks.append((f"items[{idx}].amount", item.get("amount")))

        present_count = sum(1 for _, val in required_field_checks if val is not None and str(val).strip() != "")
        total_required = max(1, len(required_field_checks))
        completeness_score = round(present_count / float(total_required), 2)

        # 2. Field-level Confidence Calculation (STRICT RULE: Agreement on NULL != High Confidence)
        def _calc_field_meta(path: str, val: Any, format_ok: bool = True, default_source: str = "observed") -> Dict[str, Any]:
            if val is None or str(val).strip().lower() in ("null", "none", "n/a", ""):
                fields_needing_review.append(path)
                return {
                    "value": None,
                    "confidence": 0.0,
                    "source": "missing",
                    "status": "missing"
                }

            agree_ratio = field_agreements.get(path, {}).get("ratio", 1.0)
            fmt_penalty = 1.0 if format_ok else 0.6
            arith_penalty = 1.0 if arithmetic_valid else 0.85

            conf = round(min(0.99, max(0.1, (0.40 * agree_ratio + 0.35 * q_score + 0.25 * fmt_penalty) * arith_penalty)), 2)

            if conf >= 0.85:
                status = "verified"
            elif conf >= 0.65:
                status = "probable"
            else:
                status = "uncertain"
                fields_needing_review.append(path)

            return {
                "value": val,
                "confidence": conf,
                "source": default_source,
                "status": status
            }

        field_confidence["vendor.name"] = _calc_field_meta("vendor.name", vendor.get("name"))
        field_confidence["vendor.address"] = _calc_field_meta("vendor.address", vendor.get("address"))
        field_confidence["vendor.gstin"] = _calc_field_meta("vendor.gstin", vendor.get("gstin"), format_ok=gstin_valid)
        field_confidence["invoice.number"] = _calc_field_meta("invoice.number", invoice.get("number"))
        field_confidence["invoice.date"] = _calc_field_meta("invoice.date", invoice.get("date"), format_ok=date_valid)
        field_confidence["financials.subtotal"] = _calc_field_meta("financials.subtotal", financials.get("subtotal"), format_ok=arithmetic_valid)
        field_confidence["financials.total"] = _calc_field_meta("financials.total", financials.get("total"), format_ok=arithmetic_valid)

        for idx, item in enumerate(items):
            field_confidence[f"items[{idx}].name"] = _calc_field_meta(f"items[{idx}].name", item.get("name"))
            field_confidence[f"items[{idx}].quantity"] = _calc_field_meta(f"items[{idx}].quantity", item.get("quantity"))
            field_confidence[f"items[{idx}].unit_price"] = _calc_field_meta(f"items[{idx}].unit_price", item.get("unit_price"))
            field_confidence[f"items[{idx}].amount"] = _calc_field_meta(f"items[{idx}].amount", item.get("amount"))

        # 3. Model Agreement vs Extraction Confidence
        model_agreement = round(consensus_details.get("overall_agreement_ratio", 0.8), 2)
        format_score = 1.0 if (date_valid and gstin_valid) else 0.7
        arithmetic_score = 1.0 if arithmetic_valid else 0.4

        extraction_confidence = round(
            self.w_agreement * model_agreement +
            self.w_completeness * completeness_score +
            self.w_quality * q_score +
            self.w_format * format_score +
            self.w_arithmetic * arithmetic_score,
            2
        )

        if extraction_confidence >= self.high_threshold and completeness_score >= 0.80:
            level = "HIGH"
        elif extraction_confidence >= self.medium_threshold:
            level = "MEDIUM"
        else:
            level = "LOW"

        accuracy_signals = {
            "model_agreement": model_agreement,
            "completeness": completeness_score,
            "validation": 1.0 if arithmetic_valid else 0.5,
            "ocr_agreement": 0.85
        }

        return extraction_confidence, level, field_confidence, accuracy_signals, fields_needing_review

confidence_service = ConfidenceService()
