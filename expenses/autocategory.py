import re

from .models import Expense, MerchantRule

FALLBACK = "Miscellaneous"

# Checked in order; first match wins.
KEYWORDS = [
    ("Healthcare", ["pharmacy", "medical", "medicine", "medicines", "hospital", "clinic",
                    "apollo", "medplus", "netmeds", "pharmeasy", "doctor", "diagnostic", "dental"]),
    ("Groceries", ["milk", "dairy", "kirana", "grocery", "groceries", "supermarket", "vegetables",
                   "fruits", "bigbasket", "blinkit", "zepto", "instamart", "dmart",
                   "reliance fresh", "amazon fresh"]),
    ("Food & Dining", ["restaurant", "cafe", "hotel", "dhaba", "bakery", "swiggy", "zomato",
                       "pizza", "burger", "biryani", "dominos", "kfc", "mcdonalds", "starbucks"]),
    ("Bar tabs", ["bar", "pub", "brewery", "wine", "beer", "liquor"]),
    ("Taxi fare", ["uber", "ola", "rapido", "taxi", "cab", "auto"]),
    ("Transportation", ["petrol", "diesel", "fuel", "indian oil", "bharat petroleum", "hpcl",
                        "metro", "irctc", "railway", "bus", "redbus", "parking", "fastag", "toll"]),
    ("Monthly bill", ["electricity", "recharge", "jio", "airtel", "bsnl", "broadband", "wifi",
                      "rent", "gas bill", "water bill", "dth", "netflix", "spotify", "hotstar"]),
    ("Electronics", ["croma", "reliance digital", "vijay sales", "electronics", "mobile store"]),
    ("Online shopping", ["amazon", "flipkart", "myntra", "meesho", "ajio", "nykaa"]),
]

VALID = {value for value, _ in Expense.CATEGORY_CHOICES}


def normalize_merchant(merchant):
    return re.sub(r"\s+", " ", (merchant or "").strip().lower())


def _matches(text, word):
    return re.search(r"\b" + re.escape(word) + r"\b", text) is not None


def categorize(merchant, owner=None):
    """Learned rule for this user -> keyword match -> Miscellaneous."""
    name = normalize_merchant(merchant)

    if owner is not None and name:
        rule = MerchantRule.objects.filter(owner=owner, merchant=name).first()
        if rule and rule.category in VALID:
            return rule.category

    for category, words in KEYWORDS:
        if category in VALID and any(_matches(name, w) for w in words):
            return category

    return FALLBACK


def remember_rule(owner, merchant, category):
    name = normalize_merchant(merchant)
    if owner is None or not name or category not in VALID:
        return None
    rule, _ = MerchantRule.objects.update_or_create(
        owner=owner, merchant=name, defaults={"category": category}
    )
    return rule
