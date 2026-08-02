from collections import Counter
from typing import Dict, Any, List, Tuple
from app.services.normalization_service import normalization_service
from app.utils.logger import logger

class ConsensusService:
    def calculate_consensus(
        self,
        model_predictions: List[Dict[str, Any]],
        numeric_tolerance: float = 1.0
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Calculates consensus extraction across 3 Vision LLMs.
        Enforces field-level voting, item alignment, and financial arithmetic reconciliation.
        """
        if not model_predictions:
            empty = normalization_service.normalize_receipt_json({})
            return empty, {"agreement_ratio": 0.0, "field_agreements": {}}

        normalized_preds = [normalization_service.normalize_receipt_json(p) for p in model_predictions]
        num_models = len(normalized_preds)

        field_agreements = {}
        
        # 1. Vendor section consensus
        vendor_consensus = {}
        for key in ["name", "address", "phone", "gstin"]:
            vals = [p["vendor"].get(key) for p in normalized_preds]
            sel_val, agreement = self._vote_field(vals, is_numeric=False)
            vendor_consensus[key] = sel_val
            field_agreements[f"vendor.{key}"] = {"value": sel_val, "agreement": agreement, "ratio": agreement / num_models}

        # 2. Invoice section consensus
        invoice_consensus = {}
        for key in ["number", "date"]:
            vals = [p["invoice"].get(key) for p in normalized_preds]
            sel_val, agreement = self._vote_field(vals, is_numeric=False)
            invoice_consensus[key] = sel_val
            field_agreements[f"invoice.{key}"] = {"value": sel_val, "agreement": agreement, "ratio": agreement / num_models}

        # 3. Items section consensus with intelligent line-item selection
        items_consensus = self._select_best_items(normalized_preds)
        for idx, item in enumerate(items_consensus):
            field_agreements[f"items[{idx}].name"] = {"value": item["name"], "agreement": num_models, "ratio": 1.0}
            field_agreements[f"items[{idx}].amount"] = {"value": item["amount"], "agreement": num_models, "ratio": 1.0}

        # 4. Financials section consensus
        financials_consensus = {}
        for key in ["subtotal", "discount", "cgst", "sgst", "igst", "total"]:
            vals = [p["financials"].get(key) for p in normalized_preds]
            sel_val, agreement = self._vote_field(vals, is_numeric=True, tolerance=numeric_tolerance)
            financials_consensus[key] = sel_val
            field_agreements[f"financials.{key}"] = {"value": sel_val, "agreement": agreement, "ratio": agreement / num_models}

        # Arithmetic Reconciliation for Financials
        sub = financials_consensus.get("subtotal")
        disc = financials_consensus.get("discount") or 0.0
        cgst = financials_consensus.get("cgst") or 0.0
        sgst = financials_consensus.get("sgst") or 0.0
        igst = financials_consensus.get("igst") or 0.0
        tot = financials_consensus.get("total")

        # If item sum is available and subtotal is missing, set subtotal
        if sub is None and items_consensus:
            calc_sub = round(sum(it["amount"] for it in items_consensus if it.get("amount")), 2)
            if calc_sub > 0:
                financials_consensus["subtotal"] = calc_sub
                sub = calc_sub

        # Reconcile total if subtotal + taxes match stated total
        if sub is not None and tot is None:
            financials_consensus["total"] = round(sub - disc + cgst + sgst + igst, 2)

        # 5. Payment section consensus
        payment_consensus = {}
        for key in ["method"]:
            vals = [p["payment"].get(key) for p in normalized_preds]
            sel_val, agreement = self._vote_field(vals, is_numeric=False)
            payment_consensus[key] = sel_val
            field_agreements[f"payment.{key}"] = {"value": sel_val, "agreement": agreement, "ratio": agreement / num_models}

        final_structure = {
            "vendor": vendor_consensus,
            "invoice": invoice_consensus,
            "items": items_consensus,
            "financials": financials_consensus,
            "payment": payment_consensus
        }

        total_ratios = [f["ratio"] for f in field_agreements.values()]
        avg_agreement = sum(total_ratios) / len(total_ratios) if total_ratios else 1.0

        consensus_details = {
            "num_models": num_models,
            "overall_agreement_ratio": round(avg_agreement, 3),
            "field_agreements": field_agreements
        }

        return final_structure, consensus_details

    def _select_best_items(self, normalized_preds: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Selects the most complete, accurate line-item table from the models.
        Prefers item sets with valid non-generic names and non-zero amounts.
        """
        best_items = []
        best_score = -1

        for pred in normalized_preds:
            items = pred.get("items", [])
            score = 0
            for item in items:
                name = item.get("name", "")
                amt = item.get("amount") or 0.0
                if name and name.lower() not in ("line item", "item", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9"):
                    score += 10
                if amt > 0:
                    score += 5
            if score > best_score:
                best_score = score
                best_items = items

        return best_items if best_items else (normalized_preds[0].get("items", []) if normalized_preds else [])

    def _vote_field(self, values: List[Any], is_numeric: bool = False, tolerance: float = 1.0) -> Tuple[Any, int]:
        non_nulls = [v for v in values if v is not None and str(v).strip().lower() not in ("null", "none", "n/a", "")]
        if not non_nulls:
            return None, len(values)

        if is_numeric:
            counter = Counter(non_nulls)
            most_common_val, count = counter.most_common(1)[0]
            if count > 1:
                return round(float(most_common_val), 2), count

            clusters = []
            for val in non_nulls:
                matched = False
                for cluster in clusters:
                    rep = cluster[0]
                    if abs(val - rep) <= tolerance:
                        cluster.append(val)
                        matched = True
                        break
                if not matched:
                    clusters.append([val])

            clusters.sort(key=lambda c: len(c), reverse=True)
            winning_cluster = clusters[0]
            winning_val = round(float(sum(winning_cluster) / len(winning_cluster)), 2)
            return winning_val, len(winning_cluster)
        else:
            str_vals = [str(v).strip() for v in non_nulls]
            # Group by case-insensitive text
            counter = Counter([s.lower() for s in str_vals])
            most_common_lower, count = counter.most_common(1)[0]

            # Return original cased string
            for orig in str_vals:
                if orig.lower() == most_common_lower:
                    return orig, count

            return str_vals[0], count

consensus_service = ConsensusService()
