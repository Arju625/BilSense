import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Extraction(Base):
    __tablename__ = "final_extractions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    receipt_id = Column(String(36), ForeignKey("receipts.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    
    # Standard 12-field normalized structured receipt JSON
    structured_data = Column(JSON, nullable=False)
    
    # Field consensus metadata (agreement ratio per field, field confidence)
    consensus_details = Column(JSON, nullable=True)
    
    # Financial & format validation results
    validation_results = Column(JSON, nullable=True)
    
    confidence_score = Column(Float, nullable=False, default=0.0) # 0.0 to 1.0
    confidence_level = Column(String(20), nullable=False, default="LOW") # HIGH, MEDIUM, LOW
    validation_status = Column(String(50), nullable=False, default="valid") # valid, invalid, warnings
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    receipt = relationship("Receipt", back_populates="extraction")
