import time
import base64
import os
import requests
from typing import Dict, Any, List, Tuple, Optional
from app.services.preprocessing_service import preprocessing_service
from app.services.prompt_templates import ROW_VERIFICATION_PROMPT
from app.utils.json_parser import parse_json_from_llm
from app.utils.logger import logger

class SecondPassService:
    def verify_problematic_fields(
        self,
        image_path: str,
        consensus_data: Dict[str, Any],
        consensus_details: Dict[str, Any],
        validation_results: Dict[str, Any],
        api_key: Optional[str] = None
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Targeted Second-Pass Verification Pipeline.
        Triggers targeted row-level and region-level second-pass extractions when
        critical fields like quantity, unit_price, gstin, or total are missing or invalid.
        """
        corrections = []
        updated_data = dict(consensus_data)
        items = list(updated_data.get("items", []) or [])

        # 1. Row-level targeted extraction for items with missing quantity or unit_price
        for idx, item in enumerate(items):
            q = item.get("quantity")
            u = item.get("unit_price")
            a = item.get("amount")

            if (q is None or u is None) and a is not None:
                crop_rel_path = preprocessing_service.crop_region(image_path, "items")
                if crop_rel_path:
                    crop_abs_path = os.path.join(os.getcwd(), crop_rel_path)
                    if os.path.exists(crop_abs_path):
                        row_res = self._verify_item_row(crop_abs_path, idx + 1, item, api_key)
                        if row_res:
                            new_q = row_res.get("quantity")
                            new_u = row_res.get("unit_price")
                            if new_q is not None or new_u is not None:
                                items[idx]["quantity"] = new_q
                                items[idx]["unit_price"] = new_u
                                corrections.append({
                                    "field_path": f"items[{idx}]",
                                    "previous_value": {"quantity": q, "unit_price": u},
                                    "corrected_value": {"quantity": new_q, "unit_price": new_u},
                                    "evidence": row_res.get("evidence", "Targeted row crop verification"),
                                    "crop_image_url": crop_rel_path
                                })
                                logger.info(f"SecondPass Row Correction [{idx+1}]: Qty={new_q}, Rate={new_u}")

        updated_data["items"] = items

        # 2. Header & Totals region check
        problem_fields = self._identify_header_total_problems(consensus_data, consensus_details, validation_results)
        for p in problem_fields:
            field_path = p["field_path"]
            region_type = p["region_type"]
            current_val = p["current_value"]

            crop_rel_path = preprocessing_service.crop_region(image_path, region_type)
            if not crop_rel_path:
                continue

            crop_abs_path = os.path.join(os.getcwd(), crop_rel_path)
            if not os.path.exists(crop_abs_path):
                continue

            verified_res = self._call_verification_llm(crop_abs_path, field_path, current_val, api_key)
            if verified_res and verified_res.get("value") is not None:
                new_val = verified_res["value"]
                conf = verified_res.get("confidence", 0.90)
                evidence = verified_res.get("evidence", "Visual region verification")

                self._update_field_by_path(updated_data, field_path, new_val)

                corrections.append({
                    "field_path": field_path,
                    "previous_value": current_val,
                    "corrected_value": new_val,
                    "confidence": conf,
                    "evidence": evidence,
                    "crop_image_url": crop_rel_path
                })

        return updated_data, corrections

    def _verify_item_row(
        self,
        crop_abs_path: str,
        row_num: int,
        item: Dict[str, Any],
        api_key: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        key = api_key or os.getenv("OPENROUTER_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            return None

        try:
            with open(crop_abs_path, "rb") as f:
                b64_img = base64.b64encode(f.read()).decode("utf-8")

            mime = "image/png" if crop_abs_path.lower().endswith(".png") else "image/jpeg"

            prompt = (
                f"Inspect ONLY Row #{row_num} of the item table on this cropped receipt section.\n"
                f"Item Description: {item.get('name')}\n"
                f"Stated Line Amount: {item.get('amount')}\n"
                "Look closely at the Quantity (Qty) and Rate/Unit Price cells for this row.\n"
                "DO NOT infer or invent values. Return JSON:\n"
                "{\n"
                '  "name": "string",\n'
                '  "quantity": float or null,\n'
                '  "unit_price": float or null,\n'
                '  "amount": float or null,\n'
                '  "evidence": "short description of visible cells"\n'
                "}\n"
                "If quantity or rate is not visible, keep it null."
            )

            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
            payload = {
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64_img}"}}
                        ]
                    }
                ]
            }

            res = requests.post(url, headers=headers, json=payload, timeout=20)
            if res.status_code == 200:
                raw_text = res.json()["choices"][0]["message"]["content"]
                return parse_json_from_llm(raw_text)
        except Exception as e:
            logger.warning(f"Targeted row verification call error: {e}")

        return None

    def _identify_header_total_problems(
        self,
        consensus_data: Dict[str, Any],
        consensus_details: Dict[str, Any],
        validation_results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        problems = []
        vendor = consensus_data.get("vendor", {}) or {}
        invoice = consensus_data.get("invoice", {}) or {}
        financials = consensus_data.get("financials", {}) or {}

        if not vendor.get("gstin"):
            problems.append({"field_path": "vendor.gstin", "region_type": "header", "current_value": None})

        if not invoice.get("number"):
            problems.append({"field_path": "invoice.number", "region_type": "header", "current_value": None})

        if not invoice.get("date"):
            problems.append({"field_path": "invoice.date", "region_type": "header", "current_value": None})

        if not validation_results.get("grand_total_valid", True) or not financials.get("total"):
            problems.append({"field_path": "financials.total", "region_type": "totals", "current_value": financials.get("total")})

        return problems[:3]

    def _call_verification_llm(
        self,
        crop_abs_path: str,
        field_path: str,
        current_val: Any,
        api_key: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        key = api_key or os.getenv("OPENROUTER_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            return None

        try:
            with open(crop_abs_path, "rb") as f:
                b64_img = base64.b64encode(f.read()).decode("utf-8")

            mime = "image/png" if crop_abs_path.lower().endswith(".png") else "image/jpeg"

            prompt = (
                f"You are an expert auditor verifying the field '{field_path}' on this cropped section.\n"
                f"Previous value: {current_val}\n"
                "Return JSON:\n"
                "{\n"
                '  "value": "string or float or null",\n'
                '  "confidence": float 0.0-1.0,\n'
                '  "evidence": "explanation"\n'
                "}"
            )

            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
            payload = {
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64_img}"}}
                        ]
                    }
                ]
            }

            res = requests.post(url, headers=headers, json=payload, timeout=20)
            if res.status_code == 200:
                raw_text = res.json()["choices"][0]["message"]["content"]
                return parse_json_from_llm(raw_text)
        except Exception as e:
            logger.warning(f"Targeted region verification call error for {field_path}: {e}")

        return None

    def _update_field_by_path(self, data: Dict[str, Any], path: str, val: Any):
        parts = path.split(".")
        if len(parts) == 2:
            sec, key = parts
            if sec in data and isinstance(data[sec], dict):
                data[sec][key] = val

second_pass_service = SecondPassService()
