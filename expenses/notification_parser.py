import re

# Amount: "Rs 50", "Rs.50.00", "INR 50", rupee sign, or "debited by 50.0"
AMOUNT_RES = [
    re.compile(r"(?:\u20b9|\brs\.?|\binr)\s*([\d,]+(?:\.\d{1,2})?)", re.I),
    re.compile(r"\bdebited\s+(?:by|for|with)\s+([\d,]+(?:\.\d{1,2})?)", re.I),
]

# Where the merchant name ends
STOP = (r"(?=\s+(?:on|via|using|from|ref\w*|upi|txn|for|avl|bal|successful|successfully"
        r"|is|was|has|not)\b|[.,;:!|(]|$)")

MERCHANT_RES = [
    # "...on 28-Nov-26; RAMESH credited."
    re.compile(r"[;,.]\s*([A-Za-z][^;,.]*?)\s+credited\b", re.I),
    # "paid to Ramesh Kirana", "To RAMESH KUMAR On ...", "to VPA ramesh@ybl"
    re.compile(r"\b(?:to|at)\s+(.+?)" + STOP, re.I),
]

OUTGOING_RE = re.compile(r"\b(debited|debit|sent|paid|payment|spent|withdrawn)\b", re.I)
STRONG_OUT_RE = re.compile(r"\b(debited|sent|paid|spent)\b", re.I)
INCOMING_RE = re.compile(r"\b(received|credited|refund(?:ed)?|cashback)\b", re.I)

GENERIC_TITLES = {"", "phonepe", "paid", "payment successful", "payment success",
                  "transaction successful"}


def parse_notification(text, title=""):
    """Return (amount, merchant) for an outgoing payment, or None to skip."""
    text = (text or "").strip()
    title = (title or "").strip()
    full = f"{title} {text}".strip()
    if not full or not OUTGOING_RE.search(full):
        return None
    if INCOMING_RE.search(full) and not STRONG_OUT_RE.search(full):
        return None

    amount = None
    for rx in AMOUNT_RES:
        m = rx.search(full)
        if m:
            amount = float(m.group(1).replace(",", ""))
            break
    if not amount or amount <= 0:
        return None

    merchant = ""
    for rx in MERCHANT_RES:
        mm = rx.search(text) or rx.search(title)
        if mm:
            merchant = re.sub(r"^(?:vpa|upi id)\s+", "", mm.group(1).strip(), flags=re.I)
            break
    if not merchant and title.lower() not in GENERIC_TITLES:
        merchant = title
    return amount, (merchant or "PhonePe payment")[:100]
