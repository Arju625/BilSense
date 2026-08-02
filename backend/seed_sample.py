import os
import shutil
from app.core.database import SessionLocal, engine, Base
from app.models.receipt import Receipt
from app.services.storage_service import storage_service

def seed_sample_receipt():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    existing = db.query(Receipt).filter(Receipt.original_filename == "sample_handwritten_receipt.jpg").first()
    if existing:
        print(f"[!] Sample receipt already present in database (ID: {existing.id})")
        db.close()
        return existing.id

    sample_src = os.path.join(os.path.dirname(__file__), "..", "dataset", "raw", "sample_handwritten_receipt.jpg")
    target_rel = "uploads/original/sample_handwritten_receipt.jpg"

    file_size = os.path.getsize(sample_src) if os.path.exists(sample_src) else 150000

    receipt = Receipt(
        original_filename="sample_handwritten_receipt.jpg",
        filename="sample_handwritten_receipt.jpg",
        storage_path=target_rel,
        file_size=file_size,
        mime_type="image/jpeg",
        status="uploaded"
    )

    db.add(receipt)
    db.commit()
    db.refresh(receipt)

    print("[+] Seeded sample receipt successfully!")
    print(f"    Receipt ID: {receipt.id}")
    print(f"    Path: {receipt.storage_path}")
    db.close()
    return receipt.id

if __name__ == "__main__":
    seed_sample_receipt()
