import re
from datetime import datetime
from typing import Optional, Any

def normalize_amount(val: Any) -> Optional[float]:
    """
    Normalizes Indian monetary representations to float.
    Examples:
    '₹1,500.50' -> 1500.5
    'Rs. 1500/-' -> 1500.0
    'INR 1200.0' -> 1200.0
    '1500/-' -> 1500.0
    """
    if val is None or val == "":
        return None
    if isinstance(val, (int, float)):
        return float(val)

    s = str(val).strip()
    if not s or s.lower() in ("null", "none"):
        return None

    cleaned = re.sub(r"(?i)\b(rs|inr)\b\.?", " ", s)
    cleaned = re.sub(r"[₹/–-]", " ", cleaned)
    cleaned = cleaned.replace(",", "").strip()

    match = re.search(r"[-+]?\d+(?:\.\d+)?", cleaned)
    if match:
        try:
            return round(float(match.group(0)), 2)
        except ValueError:
            return None
    return None

def normalize_date(val: Any) -> Optional[str]:
    """
    Normalizes Indian & standard date formats to ISO YYYY-MM-DD.
    Examples:
    28/07/26 -> 2026-07-28
    28-07-2026 -> 2026-07-28
    2026-07-28 -> 2026-07-28
    28 July 2026 -> 2026-07-28
    """
    if not val or not isinstance(val, str):
        return None
    s = val.strip()
    if not s or s.lower() in ("null", "none"):
        return None

    formats_to_try = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%d %b %Y",
        "%d %B %Y",
        "%Y/%m/%d",
    ]

    for fmt in formats_to_try:
        try:
            dt = datetime.strptime(s, fmt)
            if dt.year < 100:
                dt = dt.replace(year=2000 + dt.year)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue

    return s

def normalize_gstin(val: Any) -> Optional[str]:
    """
    Cleans GSTIN string to uppercase without spaces/dashes.
    Strips 'GSTIN' prefix if attached.
    """
    if not val or not isinstance(val, str):
        return None
    s = re.sub(r"[^A-Z0-9]", "", val.upper().strip())
    if s.startswith("GSTIN"):
        s = s[5:]
    return s if len(s) >= 10 else None

def normalize_phone(val: Any) -> Optional[str]:
    if not val or not isinstance(val, str):
        return None
    digits = re.sub(r"[^\d+]", "", val.strip())
    return digits if len(digits) >= 8 else None

def normalize_string(val: Any) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() in ("null", "none"):
        return None
    return s
