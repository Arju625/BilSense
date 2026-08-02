from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.receipt import Receipt
from app.models.extraction import Extraction
from app.models.review import ReviewLog
from app.schemas.review import ReviewSubmission
from app.services.normalization_service import normalization_service

router = APIRouter(prefix="/receipts", tags=["Review"])

@router.put("/{receipt_id}/review")
def review_receipt(
    receipt_id: str,
    review_data: ReviewSubmission,
    db: Session = Depends(get_db)
):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    extraction = db.query(Extraction).filter(Extraction.receipt_id == receipt.id).first()
    if not extraction:
        raise HTTPException(status_code=400, detail="No extraction found to review")

    original_dict = extraction.structured_data or {}
    modified_dict = normalization_service.normalize_receipt_json(review_data.modified_data.dict())

    # Detect field-level changes
    changes = []
    for section in ["vendor", "invoice", "financials", "payment"]:
        orig_sec = original_dict.get(section, {}) or {}
        mod_sec = modified_dict.get(section, {}) or {}
        for key in mod_sec:
            if orig_sec.get(key) != mod_sec.get(key):
                changes.append({
                    "field": f"{section}.{key}",
                    "before": orig_sec.get(key),
                    "after": mod_sec.get(key)
                })

    # Log review
    log = ReviewLog(
        receipt_id=receipt.id,
        reviewer_id="user",
        original_data=original_dict,
        modified_data=modified_dict,
        field_changes=changes,
        review_notes=review_data.review_notes,
        status="approved" if review_data.action == "approve" else "rejected"
    )
    db.add(log)

    # Update final extraction & receipt status
    extraction.structured_data = modified_dict
    receipt.status = "approved" if review_data.action == "approve" else "rejected"

    db.commit()
    db.refresh(receipt)

    return {
        "receipt_id": receipt.id,
        "status": receipt.status,
        "modified_data": modified_dict,
        "field_changes": changes,
        "review_notes": review_data.review_notes
    }
