KEYWORDS = {
    "Groceries": ["milk", "grocery", "groceries", "supermarket", "vegetable", "fruit", "bigbasket", "blinkit", "zepto", "dmart", "kirana"],
    "Taxi fare": ["petrol", "fuel", "uber", "ola", "rapido", "metro", "rickshaw", "parking"],
    "Bar tabs": ["restaurant", "cafe", "swiggy", "zomato", "food", "dining", "pizza", "biryani"],
    "Monthly bill": ["recharge", "electricity", "water bill", "broadband", "jio", "airtel", "netflix", "spotify", "rent", "insurance"],
    "Electronics": ["mobile", "laptop", "electronics", "croma", "mediamarkt"],
    "Online shopping": ["amazon", "flipkart", "myntra", "meesho"],
}

def categorize(text):
    text = text.lower()
    for category, words in KEYWORDS.items():
        if any(word in text for word in words):
            return category
    return "Miscellaneous"