from typing import List, Optional
from pydantic import BaseModel, Field

class VendorSchema(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    gstin: Optional[str] = None

class InvoiceSchema(BaseModel):
    number: Optional[str] = None
    date: Optional[str] = None

class ReceiptItemSchema(BaseModel):
    name: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: Optional[float] = None

class FinancialsSchema(BaseModel):
    subtotal: Optional[float] = None
    discount: Optional[float] = None
    cgst: Optional[float] = None
    sgst: Optional[float] = None
    igst: Optional[float] = None
    total: Optional[float] = None

class PaymentSchema(BaseModel):
    method: Optional[str] = None

class ReceiptExtractionData(BaseModel):
    vendor: VendorSchema = Field(default_factory=VendorSchema)
    invoice: InvoiceSchema = Field(default_factory=InvoiceSchema)
    items: List[ReceiptItemSchema] = Field(default_factory=list)
    financials: FinancialsSchema = Field(default_factory=FinancialsSchema)
    payment: PaymentSchema = Field(default_factory=PaymentSchema)
