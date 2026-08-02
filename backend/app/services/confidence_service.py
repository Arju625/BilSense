from typing import Dict, Any, Tuple

class ConfidenceService:
    def __init__(
        self,
        weight_agreement: float = 0.40,
        weight_quality: float = 0.20,
        weight_format: float = 0.15,
        weight_arithmetic: float = 0.15,
        weight_cross_field: float = 0.10,
        high_threshold: float = 0.85,
        medium_threshold: float = 0.65
    ):
        self.w_agreement = weight_agreement
        self.w_quality = weight_quality
        self.w_format = weight_format
        self.w_arithmetic = weight_arithmetic
        self.w_cross_field = weight_cross_field
        self.high_threshold = high_threshold
        self.medium_threshold = medium_threshold

    def calculate_confidence(
        self,
        consensus_details: Dict[str, Any],
        quality_score: float,
        validation_results: Dict[str, Any],
        receipt_data: Dict[str, Any]
    ) -> Tuple[float, str]:
        """
        Calculates confidence score (0.0 to 1.0) and level ('HIGH', 'MEDIUM', 'LOW')
        """
        # 1. Model Agreement score (0.0 - 1.0)
        agreement_score = consensus_details.get("overall_agreement_ratio", 0.5)

        # 2. Image Quality score (0.0 - 1.0)
        q_score = quality_score if quality_score is not None else 0.5

        # 3. Format Validity (date & gstin format check)
        date_ok = 1.0 if validation_results.get("date_valid") else 0.0
        gstin_ok = 1.0 if validation_results.get("gstin_format_valid") else 0.5
        format_score = (date_ok + gstin_ok) / 2.0

        # 4. Arithmetic Validation score
        arithmetic_score = 1.0 if validation_results.get("arithmetic_valid") else 0.2

        # 5. Cross-field consistency (vendor name exists, total exists)
        vendor_name = receipt_data.get("vendor", {}).get("name")
        total = receipt_data.get("financials", {}).get("total")
        cross_field_score = 0.0
        if vendor_name:
            cross_field_score += 0.5
        if total is not None and total > 0:
            cross_field_score += 0.5

        # Weighted final confidence
        total_confidence = (
            self.w_agreement * agreement_score +
            self.w_quality * q_score +
            self.w_format * format_score +
            self.w_arithmetic * arithmetic_score +
            self.w_cross_field * cross_field_score
        )

        final_score = round(min(1.0, max(0.0, total_confidence)), 2)

        if final_score >= self.high_threshold:
            level = "HIGH"
        elif final_score >= self.medium_threshold:
            level = "MEDIUM"
        else:
            level = "LOW"

        return final_score, level

confidence_service = ConfidenceService()
