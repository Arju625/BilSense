from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.models.receipt import Receipt
from app.models.extraction import Extraction
from app.models.zoho_transaction import ZohoTransaction
from app.schemas.zoho import ZohoSyncRequest
from app.services.zoho_service import zoho_service

router = APIRouter(tags=["Zoho Books"])

@router.get("/zoho/connect")
def zoho_connect():
    auth_url = zoho_service.get_authorization_url()
    return {"authorization_url": auth_url}

@router.get("/zoho/callback")
def zoho_callback(code: str = Query(...)):
    token_res = zoho_service.exchange_code_for_token(code)
    # Redirect back to frontend dashboard with status
    return RedirectResponse(url=f"{settings.FRONTEND_URL}/dashboard?zoho_connected=true")

@router.post("/receipts/{receipt_id}/zoho-sync")
def sync_receipt_to_zoho(
    receipt_id: str,
    sync_req: ZohoSyncRequest = None,
    db: Session = Depends(get_db)
):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    ext = db.query(Extraction).filter(Extraction.receipt_id == receipt.id).first()
    if not ext or not ext.structured_data:
        raise HTTPException(status_code=400, detail="Receipt has no extracted data to sync")

    data = ext.structured_data
    tx_type = sync_req.transaction_type if sync_req else "expense"
    vendor_name = data.get("vendor", {}).get("name") or "Unspecified Vendor"
    total_amount = data.get("financials", {}).get("total") or 0.0
    date_str = data.get("invoice", {}).get("date") or "2026-08-01"
    inv_num = data.get("invoice", {}).get("number") or f"INV-{receipt.id[:6]}"

    if tx_type == "expense":
        zoho_res = zoho_service.create_expense(
            access_token="mock_token",
            vendor_name=vendor_name,
            amount=total_amount,
            date_str=date_str,
            reference_number=inv_num
        )
        entity_id = zoho_res.get("expense", {}).get("expense_id", "exp_mock_123")
    else:
        items = data.get("items", []) or [{"name": "Receipt Expense", "unit_price": total_amount, "quantity": 1.0}]
        zoho_res = zoho_service.create_bill(
            access_token="mock_token",
            vendor_name=vendor_name,
            bill_number=inv_num,
            date_str=date_str,
            line_items=items,
            total=total_amount
        )
        entity_id = zoho_res.get("bill", {}).get("bill_id", "bill_mock_123")

    zoho_tx = ZohoTransaction(
        receipt_id=receipt.id,
        transaction_type=tx_type,
        zoho_entity_id=entity_id,
        sync_status="success",
        request_payload={"vendor_name": vendor_name, "total": total_amount, "date": date_str},
        response_payload=zoho_res
    )
    db.add(zoho_tx)
    receipt.status = "synced_zoho"

    db.commit()
    db.refresh(receipt)

    return {
        "receipt_id": receipt.id,
        "transaction_type": tx_type,
        "sync_status": "success",
        "zoho_entity_id": entity_id,
        "response_payload": zoho_res
    }
