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
        Handles flexible schema variations from multimodal LLMs and OCR (list/dict items, alternative keys).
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
                # Extract flexible field names
                name = (
                    item.get("name")
                    or item.get("description")
                    or item.get("particulars")
                    or item.get("item_name")
                    or item.get("item")
                    or item.get("product")
                )
                qty = item.get("quantity") or item.get("qty") or item.get("count") or 1.0
                price = item.get("unit_price") or item.get("rate") or item.get("price")
                amt = item.get("amount") or item.get("total") or item.get("line_total")

                # If amount is missing, calculate qty * price
                norm_qty = normalize_amount(qty) or 1.0
                norm_price = normalize_amount(price)
                norm_amt = normalize_amount(amt)

                if norm_amt is None and norm_price is not None:
                    norm_amt = round(norm_qty * norm_price, 2)
                elif norm_price is None and norm_amt is not None and norm_qty > 0:
                    norm_price = round(norm_amt / norm_qty, 2)

                if name or norm_amt:
                    normalized_items.append({
                        "name": normalize_string(name) or "Line Item",
                        "quantity": norm_qty,
                        "unit_price": norm_price or norm_amt,
                        "amount": norm_amt or norm_price,
                    })

        normalized_financials = {
            "subtotal": normalize_amount(financials.get("subtotal")),
            "discount": normalize_amount(financials.get("discount")),
            "cgst": normalize_amount(financials.get("cgst")),
            "sgst": normalize_amount(financials.get("sgst")),
            "igst": normalize_amount(financials.get("igst")),
            "total": normalize_amount(financials.get("total")),
        }

        # Auto-calculate subtotal if missing
        if normalized_financials["subtotal"] is None and normalized_items:
            item_sum = sum(it["amount"] for it in normalized_items if it["amount"] is not None)
            if item_sum > 0:
                normalized_financials["subtotal"] = round(item_sum, 2)

        # Auto-calculate total if missing
        if normalized_financials["total"] is None and normalized_financials["subtotal"] is not None:
            sub = normalized_financials["subtotal"]
            disc = normalized_financials["discount"] or 0.0
            cgst = normalized_financials["cgst"] or 0.0
            sgst = normalized_financials["sgst"] or 0.0
            igst = normalized_financials["igst"] or 0.0
            normalized_financials["total"] = round(sub - disc + cgst + sgst + igst, 2)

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
