from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel
from app.schemas.receipt import ReceiptExtractionData

class ReceiptUploadResponse(BaseModel):
    id: str
    original_filename: str
    filename: str
    file_size: int
    mime_type: str
    status: str
    storage_path: str
    created_at: datetime

class PreprocessResponse(BaseModel):
    receipt_id: str
    original_path: str
    preprocessed_path: str
    quality_score: float
    difficulty: str
    quality_metrics: Dict[str, Any]

class ModelPredictionResult(BaseModel):
    provider_name: str
    model_name: str
    raw_response: Optional[Any] = None
    structured_response: ReceiptExtractionData
    latency_ms: float
    prompt_tokens: Optional[int] = 0
    completion_tokens: Optional[int] = 0
    estimated_cost: float

class ExtractionResponse(BaseModel):
    receipt_id: str
    status: str
    difficulty: str
    quality_score: float
    final_extraction: ReceiptExtractionData
    confidence_score: float
    confidence_level: str
    validation_status: str
    validation_results: Dict[str, Any]
    consensus_details: Dict[str, Any]
    model_predictions: List[ModelPredictionResult]

class ReceiptDetailResponse(BaseModel):
    id: str
    original_filename: str
    filename: str
    storage_path: str
    preprocessed_path: Optional[str] = None
    quality_score: Optional[float] = None
    difficulty: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    extraction: Optional[Dict[str, Any]] = None
    model_predictions: List[Dict[str, Any]] = []
    zoho_transactions: List[Dict[str, Any]] = []
