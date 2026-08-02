import os
import sys
import json
import logging

# Ensure root backend directory is in sys.path
sys.path.insert(0, os.path.dirname(__file__))

from app.services.gemini_service import gemini_service
from app.services.openai_service import openai_service
from app.services.claude_service import claude_service
from app.services.normalization_service import normalization_service
from app.services.consensus_service import consensus_service
from app.services.validation_service import validation_service
from app.services.confidence_service import confidence_service
from app.services.storage_service import storage_service

def debug_full_pipeline():
    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads", "original")
    target_image = None
    
    for f in os.listdir(uploads_dir):
        if "chatgpt image" in f.lower() or "01be812a" in f.lower() or "003144" in f.lower():
            target_image = os.path.join(uploads_dir, f)
            break
            
    if not target_image:
        target_image = os.path.join(uploads_dir, "sample_handwritten_receipt.jpg")

    print("=" * 80)
    print(f"PIPELINE DEBUG TRACE FOR IMAGE: {os.path.basename(target_image)}")
    print("=" * 80)

    # 1. Gemini
    print("\n--- 1. GEMINI RAW RESPONSE ---")
    g_struct, g_lat, g_pt, g_ct, g_cost, g_raw = gemini_service.extract_receipt(target_image)
    print(g_raw)

    # 2. GPT-4o
    print("\n--- 2. GPT-4O RAW RESPONSE ---")
    o_struct, o_lat, o_pt, o_ct, o_cost, o_raw = openai_service.extract_receipt(target_image)
    print(o_raw)

    # 3. Claude
    print("\n--- 3. CLAUDE RAW RESPONSE ---")
    c_struct, c_lat, c_pt, c_ct, c_cost, c_raw = claude_service.extract_receipt(target_image)
    print(c_raw)

    # 4. Parsed Responses
    print("\n--- 4. PARSED NORMALIZED RESPONSES ---")
    g_norm = normalization_service.normalize_receipt_json(g_struct)
    o_norm = normalization_service.normalize_receipt_json(o_struct)
    c_norm = normalization_service.normalize_receipt_json(c_struct)

    print("\n[Gemini Parsed]:")
    print(json.dumps(g_norm, indent=2))

    print("\n[GPT-4o Parsed]:")
    print(json.dumps(o_norm, indent=2))

    print("\n[Claude Parsed]:")
    print(json.dumps(c_norm, indent=2))

    # 5. Consensus Response
    print("\n--- 5. CONSENSUS RESPONSE ---")
    model_results = [g_norm, o_norm, c_norm]
    consensus_data, consensus_details = consensus_service.calculate_consensus(model_results)
    print(json.dumps(consensus_data, indent=2))

    # 6. Final API Response Simulation
    print("\n--- 6. FINAL BACKEND API RESPONSE ---")
    v_status, v_results = validation_service.validate_receipt(consensus_data)
    conf_score, conf_level, field_conf, accuracy_signals, fields_needing_review = confidence_service.calculate_confidence(
        consensus_details, 0.90, v_results, consensus_data
    )

    final_api_response = {
        "status": "processed" if (conf_level == "HIGH" and v_status == "valid") else "review_required",
        "final_extraction": consensus_data,
        "confidence_score": conf_score,
        "confidence_level": conf_level,
        "completeness_score": accuracy_signals["completeness"],
        "accuracy_signals": accuracy_signals,
        "fields_needing_review": fields_needing_review,
        "field_confidence": field_conf,
        "validation_status": v_status,
        "validation_results": v_results,
        "consensus_details": consensus_details
    }
    print(json.dumps(final_api_response, indent=2))

if __name__ == "__main__":
    debug_full_pipeline()
