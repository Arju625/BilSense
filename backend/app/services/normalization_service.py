from typing import Dict, Any, List
from app.utils.normalization import (
    normalize_amount,
    normalize_date,
    normalize_gstin,
    normalize_phone,
    normalize_string
)

class NormalizationService:
    def normalize_receipt_json(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalizes structured receipt JSON into standard typed representation.
        STRICT RULE: NEVER INVENT MISSING VALUES (quantity=1 or unit_price=amount).
        Preserves nulls when values were unobserved in the image.
        """
        if not isinstance(raw_data, dict):
            raw_data = {}

        vendor = raw_data.get("vendor", {}) or {}
        invoice = raw_data.get("invoice", {}) or {}
        raw_items = raw_data.get("items", []) or []
        financials = raw_data.get("financials", {}) or {}
        payment = raw_data.get("payment", {}) or {}

        normalized_vendor = {
            "name": normalize_string(vendor.get("name") or vendor.get("vendor_name") or vendor.get("store_name")),
            "address": normalize_string(vendor.get("address") or vendor.get("vendor_address")),
            "phone": normalize_phone(vendor.get("phone") or vendor.get("phone_number")),
            "gstin": normalize_gstin(vendor.get("gstin") or vendor.get("gst_number")),
        }

        normalized_invoice = {
            "number": normalize_string(invoice.get("number") or invoice.get("invoice_number") or invoice.get("bill_no") or invoice.get("inv_no")),
            "date": normalize_date(invoice.get("date") or invoice.get("invoice_date") or invoice.get("bill_date")),
        }

        # Handle items if returned as list or dict
        items_list = []
        if isinstance(raw_items, dict):
            items_list = list(raw_items.values())
        elif isinstance(raw_items, list):
            items_list = raw_items

        normalized_items = []
        for item in items_list:
            if isinstance(item, dict):
                name = (
                    item.get("name")
                    or item.get("description")
                    or item.get("particulars")
                    or item.get("item_name")
                    or item.get("item")
                    or item.get("product")
                )
                qty = item.get("quantity") if "quantity" in item else item.get("qty")
                price = item.get("unit_price") if "unit_price" in item else item.get("rate") if "rate" in item else item.get("price")
                amt = item.get("amount") if "amount" in item else item.get("total") if "total" in item else item.get("line_total")

                norm_qty = normalize_amount(qty) if qty is not None else None
                norm_price = normalize_amount(price) if price is not None else None
                norm_amt = normalize_amount(amt) if amt is not None else None

                if name or norm_amt or norm_price or norm_qty:
                    normalized_items.append({
                        "name": normalize_string(name) or "Line Item",
                        "quantity": norm_qty,
                        "unit_price": norm_price,
                        "amount": norm_amt,
                    })

        normalized_financials = {
            "subtotal": normalize_amount(financials.get("subtotal")),
            "discount": normalize_amount(financials.get("discount")),
            "cgst": normalize_amount(financials.get("cgst")),
            "sgst": normalize_amount(financials.get("sgst")),
            "igst": normalize_amount(financials.get("igst")),
            "total": normalize_amount(financials.get("total")),
        }

        normalized_payment = {
            "method": normalize_string(payment.get("method") or payment.get("payment_method") or payment.get("mode")),
        }

        return {
            "vendor": normalized_vendor,
            "invoice": normalized_invoice,
            "items": normalized_items,
            "financials": normalized_financials,
            "payment": normalized_payment,
        }

normalization_service = NormalizationService()
