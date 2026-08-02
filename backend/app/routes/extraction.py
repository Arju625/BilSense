from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.receipt import Receipt
from app.services.preprocessing_service import preprocessing_service
from app.services.difficulty_service import difficulty_service
from app.services.extraction_service import extraction_service

router = APIRouter(prefix="/receipts", tags=["Extraction"])

@router.post("/{receipt_id}/preprocess")
def preprocess_receipt(receipt_id: str, db: Session = Depends(get_db)):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    try:
        prep_rel, prep_abs, prep_metrics = preprocessing_service.preprocess(receipt.storage_path, receipt.filename)
        q_score, difficulty, diff_metrics = difficulty_service.analyze_difficulty(prep_abs)

        if diff_metrics.get("classification") == "unusable":
            raise HTTPException(
                status_code=400,
                detail="Uploaded receipt image is completely unreadable or blurred. Please upload a clearer photograph."
            )

        receipt.preprocessed_path = prep_rel
        receipt.quality_score = q_score
        receipt.difficulty = difficulty
        receipt.quality_metrics = {**prep_metrics, **diff_metrics}
        receipt.status = "preprocessed"

        db.commit()
        db.refresh(receipt)

        return {
            "receipt_id": receipt.id,
            "original_path": receipt.storage_path,
            "preprocessed_path": receipt.preprocessed_path,
            "quality_score": receipt.quality_score,
            "difficulty": receipt.difficulty,
            "quality_metrics": receipt.quality_metrics
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Preprocessing error: {str(e)}")

@router.post("/{receipt_id}/extract")
def extract_receipt(
    receipt_id: str,
    enable_routing: bool = False,
    debug: bool = Query(False, description="Enable developer debug output"),
    db: Session = Depends(get_db)
):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    if not receipt.preprocessed_path:
        try:
            prep_rel, prep_abs, prep_metrics = preprocessing_service.preprocess(receipt.storage_path, receipt.filename)
            q_score, difficulty, diff_metrics = difficulty_service.analyze_difficulty(prep_abs)
            receipt.preprocessed_path = prep_rel
            receipt.quality_score = q_score
            receipt.difficulty = difficulty
            receipt.quality_metrics = {**prep_metrics, **diff_metrics}
            db.commit()
        except Exception:
            pass

    res = extraction_service.process_receipt_extraction(db, receipt, enable_routing=enable_routing)
    if not debug:
        res.pop("debug_data", None)

    return res

@router.get("/{receipt_id}/result")
def get_receipt_result(
    receipt_id: str,
    debug: bool = Query(False, description="Include debug data"),
    db: Session = Depends(get_db)
):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    if not receipt.extraction:
        raise HTTPException(status_code=400, detail="Receipt has not been extracted yet. Call /extract first.")

    ext = receipt.extraction
    models = receipt.model_predictions

    response_data = {
        "receipt_id": receipt.id,
        "status": receipt.status,
        "difficulty": receipt.difficulty,
        "quality_score": receipt.quality_score,
        "final_extraction": ext.structured_data,
        "confidence_score": ext.confidence_score,
        "confidence_level": ext.confidence_level,
        "validation_status": ext.validation_status,
        "validation_results": ext.validation_results,
        "consensus_details": ext.consensus_details,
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
        ]
    }

    if debug:
        response_data["debug_data"] = {
            "quality_metrics": receipt.quality_metrics,
            "raw_models": [m.raw_response for m in models],
            "validation": ext.validation_results
        }

    return response_data
