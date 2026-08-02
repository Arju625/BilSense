from typing import Dict, Any, Optional
from pydantic import BaseModel

class ZohoSyncRequest(BaseModel):
    transaction_type: str = "expense" # expense or bill

class ZohoSyncResponse(BaseModel):
    receipt_id: str
    transaction_type: str
    sync_status: str
    zoho_entity_id: Optional[str] = None
    response_payload: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
