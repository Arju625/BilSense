import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class ReviewLog(Base):
    __tablename__ = "review_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    receipt_id = Column(String(36), ForeignKey("receipts.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(String(255), nullable=True, default="user")
    
    original_data = Column(JSON, nullable=False)
    modified_data = Column(JSON, nullable=False)
    field_changes = Column(JSON, nullable=True) # list of changed field paths & before/after values
    review_notes = Column(String(1024), nullable=True)
    
    status = Column(String(50), nullable=False, default="approved") # approved, rejected
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    receipt = relationship("Receipt", back_populates="review_logs")
