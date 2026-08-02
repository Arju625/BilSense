import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class FieldPrediction(Base):
    __tablename__ = "field_predictions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    model_prediction_id = Column(String(36), ForeignKey("model_predictions.id", ondelete="CASCADE"), nullable=False, index=True)
    field_path = Column(String(255), nullable=False) # e.g. vendor.name, financials.total
    field_value = Column(String(1024), nullable=True)
    confidence = Column(Float, nullable=True, default=1.0)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    model_prediction = relationship("ModelPrediction", back_populates="field_predictions")
