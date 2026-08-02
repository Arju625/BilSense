import requests
import json
from typing import Dict, Any, Optional, Tuple
from app.core.config import settings
from app.utils.logger import logger

class ZohoService:
    def __init__(self):
        self.client_id = settings.ZOHO_CLIENT_ID
        self.client_secret = settings.ZOHO_CLIENT_SECRET
        self.redirect_uri = settings.ZOHO_REDIRECT_URI
        self.org_id = settings.ZOHO_ORGANIZATION_ID
        self.accounts_url = settings.ZOHO_ACCOUNTS_URL
        self.books_api_url = settings.ZOHO_BOOKS_API_URL

    def get_authorization_url(self) -> str:
        """
        Generates OAuth 2.0 authorization URL for Zoho Books.
        """
        if not self.client_id:
            return f"{settings.FRONTEND_URL}/review?zoho_status=missing_credentials"

        scope = "ZohoBooks.fullaccess.all"
        return f"{self.accounts_url}/oauth/v2/auth?scope={scope}&client_id={self.client_id}&response_type=code&access_type=offline&redirect_uri={self.redirect_uri}"

    def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """
        Exchanges authorization code for access token and refresh token.
        """
        if not self.client_id or not self.client_secret:
            return {"error": "Zoho credentials not configured"}

        url = f"{self.accounts_url}/oauth/v2/token"
        params = {
            "code": code,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code"
        }
        res = requests.post(url, params=params)
        return res.json()

    def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        """
        Refreshes access token using refresh_token.
        """
        if not self.client_id or not self.client_secret:
            return None

        url = f"{self.accounts_url}/oauth/v2/token"
        params = {
            "refresh_token": refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "refresh_token"
        }
        res = requests.post(url, params=params)
        data = res.json()
        return data.get("access_token")

    def create_expense(
        self,
        access_token: str,
        vendor_name: str,
        amount: float,
        date_str: str,
        reference_number: str = None,
        notes: str = None
    ) -> Dict[str, Any]:
        """
        Creates an Expense transaction in Zoho Books API.
        """
        if not access_token or not self.org_id:
            logger.info("Zoho access_token/org_id not present. Simulating Zoho expense creation.")
            return {
                "code": 0,
                "message": "Expense created successfully (Simulated)",
                "expense": {
                    "expense_id": "zh_exp_99812401",
                    "vendor_name": vendor_name or "General Vendor",
                    "total": amount,
                    "date": date_str,
                    "status": "unbilled"
                }
            }

        url = f"{self.books_api_url}/expenses?organization_id={self.org_id}"
        headers = {"Authorization": f"Zoho-oauthtoken {access_token}", "Content-Type": "application/json"}
        payload = {
            "account_id": "111000", # Default expense account ID
            "date": date_str,
            "amount": amount,
            "vendor_name": vendor_name,
            "reference_number": reference_number,
            "description": notes or "Automated extraction via BillSense AI"
        }
        res = requests.post(url, headers=headers, json=payload)
        return res.json()

    def create_bill(
        self,
        access_token: str,
        vendor_name: str,
        bill_number: str,
        date_str: str,
        line_items: list,
        total: float
    ) -> Dict[str, Any]:
        """
        Creates a Bill transaction in Zoho Books API.
        """
        if not access_token or not self.org_id:
            logger.info("Zoho access_token/org_id not present. Simulating Zoho bill creation.")
            return {
                "code": 0,
                "message": "Bill created successfully (Simulated)",
                "bill": {
                    "bill_id": "zh_bill_7741209",
                    "bill_number": bill_number or "BILL-001",
                    "vendor_name": vendor_name or "General Vendor",
                    "total": total,
                    "date": date_str,
                    "status": "open"
                }
            }

        url = f"{self.books_api_url}/bills?organization_id={self.org_id}"
        headers = {"Authorization": f"Zoho-oauthtoken {access_token}", "Content-Type": "application/json"}
        items_payload = []
        for item in line_items:
            items_payload.append({
                "name": item.get("name") or "General Item",
                "rate": item.get("unit_price") or item.get("amount") or 0.0,
                "quantity": item.get("quantity") or 1.0,
            })
        payload = {
            "vendor_name": vendor_name,
            "bill_number": bill_number,
            "date": date_str,
            "line_items": items_payload
        }
        res = requests.post(url, headers=headers, json=payload)
        return res.json()

zoho_service = ZohoService()
