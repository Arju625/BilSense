import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class ZohoTransaction(Base):
    __tablename__ = "zoho_transactions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    receipt_id = Column(String(36), ForeignKey("receipts.id", ondelete="CASCADE"), nullable=False, index=True)
    
    transaction_type = Column(String(50), nullable=False, default="expense") # expense or bill
    zoho_entity_id = Column(String(255), nullable=True) # e.g. expense_id or bill_id in Zoho
    sync_status = Column(String(50), nullable=False, default="pending") # pending, success, failed
    
    request_payload = Column(JSON, nullable=True)
    response_payload = Column(JSON, nullable=True)
    error_message = Column(String(1024), nullable=True)
    
    synced_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    receipt = relationship("Receipt", back_populates="zoho_transactions")
