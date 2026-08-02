from typing import Dict, Any, Optional
from pydantic import BaseModel
from app.schemas.receipt import ReceiptExtractionData

class ReviewSubmission(BaseModel):
    modified_data: ReceiptExtractionData
    review_notes: Optional[str] = None
    action: str = "approve" # approve or reject

class ReviewResponse(BaseModel):
    receipt_id: str
    status: str
    modified_data: ReceiptExtractionData
    field_changes: Dict[str, Any]
    review_notes: Optional[str] = None
