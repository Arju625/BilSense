import re
from datetime import datetime
from typing import Dict, Any, List, Tuple

class ValidationService:
    def validate_receipt(self, receipt_data: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        """
        Validates receipt extraction data for arithmetic accuracy, GSTIN format, and date validity.
        Returns: (status ['valid', 'warnings', 'invalid'], validation_results_dict)
        """
        financials = receipt_data.get("financials", {}) or {}
        invoice = receipt_data.get("invoice", {}) or {}
        vendor = receipt_data.get("vendor", {}) or {}
        items = receipt_data.get("items", []) or []

        warnings = []
        errors = []

        # 1. Arithmetic Validation
        subtotal = financials.get("subtotal")
        discount = financials.get("discount") or 0.0
        cgst = financials.get("cgst") or 0.0
        sgst = financials.get("sgst") or 0.0
        igst = financials.get("igst") or 0.0
        total = financials.get("total")

        # Item sum check
        if items and subtotal is not None:
            item_amounts = [it.get("amount") for it in items if it.get("amount") is not None]
            if item_amounts:
                calc_subtotal = round(sum(item_amounts), 2)
                if abs(calc_subtotal - subtotal) > 2.0:
                    warnings.append(f"Item sum ({calc_subtotal}) does not match subtotal ({subtotal})")

        # Line item price * quantity check
        for idx, item in enumerate(items):
            q = item.get("quantity")
            u = item.get("unit_price")
            a = item.get("amount")
            if q is not None and u is not None and a is not None:
                calc_a = round(q * u, 2)
                if abs(calc_a - a) > 1.0:
                    warnings.append(f"Item #{idx+1} '{item.get('name')}' amount ({a}) does not match Qty * Unit Price ({calc_a})")

        # Total check: subtotal - discount + taxes ≈ total
        if subtotal is not None and total is not None:
            calc_total = round(subtotal - discount + cgst + sgst + igst, 2)
            if abs(calc_total - total) > 2.0:
                warnings.append(f"Calculated total ({calc_total}) does not match stated total ({total})")

        # 2. Date Validation
        date_str = invoice.get("date")
        date_valid = False
        if date_str:
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                if dt.year < 2000 or dt > datetime.now():
                    warnings.append(f"Invoice date {date_str} is out of expected range")
                else:
                    date_valid = True
            except ValueError:
                warnings.append(f"Invalid date format: {date_str}")
        else:
            warnings.append("Invoice date is missing")

        # 3. GSTIN Format Validation
        gstin = vendor.get("gstin")
        gstin_format_valid = False
        if gstin:
            # 15 character Indian GSTIN regex pattern
            gstin_pattern = r"^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
            if re.match(gstin_pattern, gstin):
                gstin_format_valid = True
            else:
                warnings.append(f"GSTIN '{gstin}' does not match standard 15-digit GST format")

        status = "valid"
        if errors:
            status = "invalid"
        elif warnings:
            status = "warnings"

        results = {
            "status": status,
            "warnings": warnings,
            "errors": errors,
            "arithmetic_valid": len([w for w in warnings if "match" in w]) == 0,
            "date_valid": date_valid,
            "gstin_format_valid": gstin_format_valid,
            "gstin_verified_government_records": False, # Explicit per spec rule 14
        }

        return status, results

validation_service = ValidationService()
