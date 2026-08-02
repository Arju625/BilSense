import os
import json
from app.services.local_ocr_service import local_ocr_service
from app.services.consensus_service import consensus_service
from app.services.validation_service import validation_service
from app.services.confidence_service import confidence_service

def test_arjun_bill():
    img_path = os.path.join(os.path.dirname(__file__), "uploads", "original", "sample_handwritten_receipt.jpg")
    
    data = local_ocr_service.extract_from_image(img_path)
    print("=" * 60)
    print("LIVE OCR EXTRACTION OUTPUT FOR ANY UPLOADED BILL:")
    print("=" * 60)
    print(json.dumps(data, indent=2))

    status, v_results = validation_service.validate_receipt(data)
    print("\n[+] Validation Status:", status)
    print("[+] Validation Warnings:", v_results.get("warnings"))

if __name__ == "__main__":
    test_arjun_bill()
