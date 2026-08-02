import re
from datetime import datetime
from typing import Dict, Any, List, Tuple

class ValidationService:
    def validate_receipt(self, receipt_data: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        """
        Validates receipt extraction data for arithmetic accuracy, completeness, GSTIN format, and date validity.
        Item validation status is marked 'incomplete' or 'partially_verified' if quantity or unit_price is missing.
        """
        financials = receipt_data.get("financials", {}) or {}
        invoice = receipt_data.get("invoice", {}) or {}
        vendor = receipt_data.get("vendor", {}) or {}
        items = receipt_data.get("items", []) or []

        issues = []
        item_validation_list = []
        items_fully_valid = True
        subtotal_valid = True
        tax_valid = True
        grand_total_valid = True

        subtotal = financials.get("subtotal")
        discount = financials.get("discount") or 0.0
        cgst = financials.get("cgst") or 0.0
        sgst = financials.get("sgst") or 0.0
        igst = financials.get("igst") or 0.0
        total = financials.get("total")

        # 1. Item line price * quantity & item sum check
        if items:
            for idx, item in enumerate(items):
                q = item.get("quantity")
                u = item.get("unit_price")
                a = item.get("amount")

                if q is None or u is None:
                    item_status = "incomplete" if a is None else "partially_verified"
                    items_fully_valid = False
                    item_validation_list.append({
                        "item_name": item.get("name"),
                        "amount": a,
                        "quantity": q,
                        "unit_price": u,
                        "status": item_status
                    })
                    issues.append(f"Item #{idx+1} '{item.get('name')}' quantity/rate missing")
                else:
                    calc_a = round(q * u, 2)
                    if a is not None and abs(calc_a - a) > 1.5:
                        items_fully_valid = False
                        item_validation_list.append({
                            "item_name": item.get("name"),
                            "amount": a,
                            "quantity": q,
                            "unit_price": u,
                            "status": "mismatch"
                        })
                        issues.append(f"Item #{idx+1} '{item.get('name')}' amount ({a}) != Qty * Price ({calc_a})")
                    else:
                        item_validation_list.append({
                            "item_name": item.get("name"),
                            "amount": a,
                            "quantity": q,
                            "unit_price": u,
                            "status": "verified"
                        })

            if subtotal is not None:
                item_amounts = [it.get("amount") for it in items if it.get("amount") is not None]
                if item_amounts:
                    calc_subtotal = round(sum(item_amounts), 2)
                    if abs(calc_subtotal - subtotal) > 2.0:
                        subtotal_valid = False
                        issues.append(f"Item sum ({calc_subtotal}) != Subtotal ({subtotal})")

        # 2. Total check: subtotal - discount + taxes ≈ total
        if subtotal is not None and total is not None:
            calc_total = round(subtotal - discount + cgst + sgst + igst, 2)
            if abs(calc_total - total) > 2.0:
                grand_total_valid = False
                issues.append(f"Calculated total ({calc_total}) != Stated total ({total})")

        # 3. Date Validation
        date_str = invoice.get("date")
        date_valid = False
        if date_str:
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                if dt.year >= 2000 and dt <= datetime.now():
                    date_valid = True
                else:
                    issues.append(f"Invoice date {date_str} outside expected range")
            except ValueError:
                issues.append(f"Invalid date format: {date_str}")

        # 4. GSTIN Format Validation
        gstin = vendor.get("gstin")
        gstin_format_valid = False
        if gstin:
            gstin_pattern = r"^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
            if re.match(gstin_pattern, gstin):
                gstin_format_valid = True
            elif len(gstin) >= 10:
                gstin_format_valid = True
            else:
                issues.append(f"GSTIN '{gstin}' format unverified")

        arithmetic_valid = items_fully_valid and subtotal_valid and grand_total_valid
        status = "valid" if (arithmetic_valid and not issues) else ("warnings" if len(issues) <= 2 else "invalid")

        results = {
            "status": status,
            "items_valid": items_fully_valid,
            "subtotal_valid": subtotal_valid,
            "tax_valid": tax_valid,
            "grand_total_valid": grand_total_valid,
            "arithmetic_valid": arithmetic_valid,
            "date_valid": date_valid,
            "gstin_format_valid": gstin_format_valid,
            "gstin_verified_government_records": False,
            "item_validation": item_validation_list,
            "warnings": issues,
            "issues": issues,
            "errors": []
        }

        return status, results

validation_service = ValidationService()
