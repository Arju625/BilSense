import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base

class Receipt(Base):
    __tablename__ = "receipts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    original_filename = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False, unique=True)
    storage_path = Column(String(512), nullable=False)
    preprocessed_path = Column(String(512), nullable=True)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=False)
    
    # Image Quality / Difficulty metrics
    quality_score = Column(Float, nullable=True)
    difficulty = Column(String(20), nullable=True, default="medium") # easy, medium, hard
    quality_metrics = Column(JSON, nullable=True) # blur, brightness, contrast, resolution, rotation

    # Processing Status: uploaded, preprocessed, extracting, processed, review_required, approved, synced_zoho, failed
    status = Column(String(50), nullable=False, default="uploaded", index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    model_predictions = relationship("ModelPrediction", back_populates="receipt", cascade="all, delete-orphan")
    extraction = relationship("Extraction", back_populates="receipt", uselist=False, cascade="all, delete-orphan")
    review_logs = relationship("ReviewLog", back_populates="receipt", cascade="all, delete-orphan")
    zoho_transactions = relationship("ZohoTransaction", back_populates="receipt", cascade="all, delete-orphan")
