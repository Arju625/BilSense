import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.receipt import Receipt
from app.models.model_prediction import ModelPrediction
from app.models.extraction import Extraction
from app.models.zoho_transaction import ZohoTransaction
from app.services.storage_service import storage_service
from app.utils.logger import logger

router = APIRouter(prefix="/receipts", tags=["Receipts"])

@router.post("/upload")
async def upload_receipt(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Uploads a new handwritten receipt image.
    """
    if not file.content_type.startswith("image/") and not file.filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        raise HTTPException(status_code=400, detail="Only image files (PNG, JPG, JPEG, WEBP) are supported")

    content = await file.read()
    if len(content) > 15 * 1024 * 1024: # 15MB limit
        raise HTTPException(status_code=400, detail="File size exceeds 15MB limit")

    ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{os.path.splitext(file.filename)[0]}_{os.urandom(4).hex()}{ext}"
    rel_path, abs_path = storage_service.save_uploaded_file(content, unique_filename)

    receipt = Receipt(
        original_filename=file.filename,
        filename=unique_filename,
        storage_path=rel_path,
        file_size=len(content),
        mime_type=file.content_type or "image/jpeg",
        status="uploaded"
    )
    db.add(receipt)
    db.commit()
    db.refresh(receipt)

    return {
        "id": receipt.id,
        "original_filename": receipt.original_filename,
        "filename": receipt.filename,
        "file_size": receipt.file_size,
        "mime_type": receipt.mime_type,
        "status": receipt.status,
        "storage_path": receipt.storage_path,
        "created_at": receipt.created_at
    }

@router.get("")
def list_receipts(
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    query = db.query(Receipt)
    if status:
        query = query.filter(Receipt.status == status)
    
    total = query.count()
    receipts = query.order_by(Receipt.created_at.desc()).offset(offset).limit(limit).all()

    items = []
    for r in receipts:
        ext = r.extraction
        vendor_name = ext.structured_data.get("vendor", {}).get("name") if ext and ext.structured_data else None
        total_amount = ext.structured_data.get("financials", {}).get("total") if ext and ext.structured_data else None
        date_val = ext.structured_data.get("invoice", {}).get("date") if ext and ext.structured_data else None

        items.append({
            "id": r.id,
            "original_filename": r.original_filename,
            "filename": r.filename,
            "storage_path": r.storage_path,
            "preprocessed_path": r.preprocessed_path,
            "status": r.status,
            "difficulty": r.difficulty,
            "quality_score": r.quality_score,
            "vendor_name": vendor_name,
            "total_amount": total_amount,
            "invoice_date": date_val,
            "confidence_score": ext.confidence_score if ext else None,
            "confidence_level": ext.confidence_level if ext else None,
            "created_at": r.created_at
        })

    return {"total": total, "receipts": items}

@router.get("/{receipt_id}")
def get_receipt_detail(receipt_id: str, db: Session = Depends(get_db)):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    ext = db.query(Extraction).filter(Extraction.receipt_id == receipt.id).first()
    models = db.query(ModelPrediction).filter(ModelPrediction.receipt_id == receipt.id).all()
    zoho = db.query(ZohoTransaction).filter(ZohoTransaction.receipt_id == receipt.id).all()

    return {
        "id": receipt.id,
        "original_filename": receipt.original_filename,
        "filename": receipt.filename,
        "storage_path": receipt.storage_path,
        "preprocessed_path": receipt.preprocessed_path,
        "quality_score": receipt.quality_score,
        "difficulty": receipt.difficulty,
        "quality_metrics": receipt.quality_metrics,
        "status": receipt.status,
        "created_at": receipt.created_at,
        "updated_at": receipt.updated_at,
        "extraction": {
            "structured_data": ext.structured_data,
            "consensus_details": ext.consensus_details,
            "validation_results": ext.validation_results,
            "confidence_score": ext.confidence_score,
            "confidence_level": ext.confidence_level,
            "validation_status": ext.validation_status
        } if ext else None,
        "model_predictions": [
            {
                "provider_name": m.provider_name,
                "model_name": m.model_name,
                "structured_response": m.structured_response,
                "latency_ms": m.latency_ms,
                "prompt_tokens": m.prompt_tokens,
                "completion_tokens": m.completion_tokens,
                "estimated_cost": m.estimated_cost
            } for m in models
        ],
        "zoho_transactions": [
            {
                "transaction_type": z.transaction_type,
                "zoho_entity_id": z.zoho_entity_id,
                "sync_status": z.sync_status,
                "synced_at": z.synced_at
            } for z in zoho
        ]
    }
