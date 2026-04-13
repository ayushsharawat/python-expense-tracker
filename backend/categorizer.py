"""Expense categorization logic using keyword matching."""

CATEGORY_RULES = {
    "Salary/Income": ["salary", "bonus", "wage", "income"],
    "Investments/Interest": ["interest", "dividend", "investment", "return"],
    "Rent": ["rent", "landlord", "lease"],
    "Food": ["swiggy", "zomato", "dominos", "starbucks", "grocery", "restaurant", "cafe", "pizza", "burger"],
    "Travel": ["uber", "ola", "cab", "metro", "bus", "taxi", "flight", "train", "petrol", "fuel"],
    "Shopping": ["amazon", "flipkart", "mall", "store", "purchase", "shop"],
    "Bills & Utilities": ["electricity", "water", "mobile", "internet", "phone", "bill", "utility", "recharge"],
    "Entertainment": ["netflix", "spotify", "prime", "movie", "cinema", "game", "music"],
    "Healthcare": ["pharmacy", "hospital", "clinic", "doctor", "medical", "medicine"],
    "Insurance": ["insurance", "lic", "policy", "premium"],
    "Savings/Transfers": ["transfer", "savings", "deposit", "upi"],
}


def categorize_transaction(description: str) -> str:
    """
    Categorize a transaction based on keyword matching.
    
    Args:
        description: Transaction description string
        
    Returns:
        Category name (str) or "Other" if no match
    """
    if not description:
        return "Other"
    
    desc_lower = description.lower().strip()
    
    for category, keywords in CATEGORY_RULES.items():
        for keyword in keywords:
            if keyword in desc_lower:
                return category
    
    return "Other"


def clean_description(description: str) -> str:
    """Clean and normalize transaction description."""
    return description.lower().strip() if description else ""
