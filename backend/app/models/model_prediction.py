import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class ModelPrediction(Base):
    __tablename__ = "model_predictions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    receipt_id = Column(String(36), ForeignKey("receipts.id", ondelete="CASCADE"), nullable=False, index=True)
    provider_name = Column(String(50), nullable=False) # Gemini, OpenAI, Claude
    model_name = Column(String(100), nullable=False)
    
    raw_response = Column(JSON, nullable=True)
    structured_response = Column(JSON, nullable=True)
    
    latency_ms = Column(Float, nullable=False, default=0.0)
    prompt_tokens = Column(Integer, nullable=True, default=0)
    completion_tokens = Column(Integer, nullable=True, default=0)
    estimated_cost = Column(Float, nullable=False, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    receipt = relationship("Receipt", back_populates="model_predictions")
    field_predictions = relationship("FieldPrediction", back_populates="model_prediction", cascade="all, delete-orphan")
