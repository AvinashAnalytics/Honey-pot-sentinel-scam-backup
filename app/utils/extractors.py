# ═══════════════════════════════════════════════════════════════════════════════
# File: app/utils/extractors.py
# Description: Regex patterns and extraction logic for intelligence gathering
# ═══════════════════════════════════════════════════════════════════════════════

"""Intelligence extraction patterns for Indian scam messages."""

import re
from typing import Dict, List, Any


# ─────────────────────────────────────────────────────────────────────────────
# EXTRACTION PATTERNS (Comprehensive for Indian context)
# ─────────────────────────────────────────────────────────────────────────────

EXTRACTION_PATTERNS = {
    # Phone numbers (Indian mobile format)
    "phone": r'\b(?:\+91[\s-]?)?[6-9]\d{9}\b',
    
    # UPI IDs (all major Indian providers)
    "upi": r'[\w.-]+@(?:upi|paytm|ybl|okaxis|okhdfcbank|oksbi|ibl|apl|axl|icici|sbi|hdfc|kotak|axis|pockets|fbl|barodampay|uboi|citi|dbs|federal|indus|pnb|rbl|yesbank|aubank|equitas|fino|jio|freecharge|amazonpay|gpay|phonepe|airtel|postbank|dlb)\b',
    
    # Bank account numbers (9-18 digits)
    "bank_account": r'\b\d{9,18}\b',
    
    # IFSC codes (standard format)
    "ifsc": r'\b[A-Z]{4}0[A-Z0-9]{6}\b',
    
    # Email addresses
    "email": r'[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}',
    
    # URLs (full and shortened)
    "url": r'https?://[^\s<>"{}|\\^`\[\]]+',
    "url_short": r'(?:bit\.ly|tinyurl\.com|goo\.gl|t\.co|is\.gd|buff\.ly|rebrand\.ly|cutt\.ly|shorturl\.at)/[\w]+',
    
    # PAN card (Indian format)
    "pan": r'\b[A-Z]{5}\d{4}[A-Z]\b',
    
    # Aadhar number (Indian format)
    "aadhar": r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
    
    # Monetary amounts (Indian format)
    "amount": r'(?:Rs\.?|₹|INR|rupees?)\s*[\d,]+(?:\.\d{2})?|\b\d+(?:,\d{3})*\s*(?:lakh|crore|thousand|hundred)\b',
    
    # Crypto wallet addresses
    "crypto_btc": r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b',
    "crypto_eth": r'\b0x[a-fA-F0-9]{40}\b',
}


# ─────────────────────────────────────────────────────────────────────────────
# EXTRACTION FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def extract_all(message: str) -> Dict[str, List[str]]:
    """
    Extract all intelligence from message using regex patterns.
    
    Args:
        message: The message to extract from
        
    Returns:
        Dictionary with lists of extracted entities
    """
    intelligence = {
        "phone_numbers": [],
        "upi_ids": [],
        "bank_accounts": [],
        "ifsc_codes": [],
        "emails": [],
        "urls": [],
        "pan_cards": [],
        "aadhar_numbers": [],
        "amounts": [],
        "crypto_addresses": [],
        "keywords": []
    }
    
    # Extract phone numbers
    phones = re.findall(EXTRACTION_PATTERNS["phone"], message)
    intelligence["phone_numbers"] = list(set(phones))
    
    # Extract UPI IDs
    upis = re.findall(EXTRACTION_PATTERNS["upi"], message, re.IGNORECASE)
    intelligence["upi_ids"] = list(set(upis))
    
    # Extract emails
    emails = re.findall(EXTRACTION_PATTERNS["email"], message)
    # Filter out UPI IDs from emails
    emails = [e for e in emails if "@upi" not in e.lower() and "@paytm" not in e.lower()]
    intelligence["emails"] = list(set(emails))
    
    # Extract URLs
    urls = re.findall(EXTRACTION_PATTERNS["url"], message)
    short_urls = re.findall(EXTRACTION_PATTERNS["url_short"], message)
    intelligence["urls"] = list(set(urls + short_urls))
    
    # Extract IFSC codes
    ifsc = re.findall(EXTRACTION_PATTERNS["ifsc"], message)
    intelligence["ifsc_codes"] = list(set(ifsc))
    
    # Extract PAN cards
    pan = re.findall(EXTRACTION_PATTERNS["pan"], message)
    intelligence["pan_cards"] = list(set(pan))
    
    # Extract Aadhar numbers
    aadhar = re.findall(EXTRACTION_PATTERNS["aadhar"], message)
    intelligence["aadhar_numbers"] = list(set(aadhar))
    
    # Extract amounts
    amounts = re.findall(EXTRACTION_PATTERNS["amount"], message, re.IGNORECASE)
    intelligence["amounts"] = list(set(amounts))
    
    # Extract crypto addresses
    btc = re.findall(EXTRACTION_PATTERNS["crypto_btc"], message)
    eth = re.findall(EXTRACTION_PATTERNS["crypto_eth"], message)
    intelligence["crypto_addresses"] = list(set(btc + eth))
    
    # Bank accounts (filter out dates, phones, and short numbers)
    potential_accounts = re.findall(EXTRACTION_PATTERNS["bank_account"], message)
    intelligence["bank_accounts"] = [
        acc for acc in set(potential_accounts) 
        if len(acc) >= 11 and acc not in intelligence["phone_numbers"]
    ]
    
    # Extract suspicious keywords
    intelligence["keywords"] = extract_keywords(message)
    
    return intelligence


def extract_keywords(message: str) -> List[str]:
    """Extract suspicious keywords from message."""
    message_lower = message.lower()
    
    suspicious_keywords = [
        "won", "winner", "lottery", "prize", "lucky draw", "jackpot",
        "crore", "lakh", "claim", "congratulations", "selected",
        "job offer", "work from home", "earn money", "hiring",
        "kyc", "account blocked", "verify", "otp", "suspend",
        "invest", "guaranteed returns", "double money", "profit",
        "instant loan", "processing fee", "pre-approved",
        "tax refund", "legal notice", "arrest warrant",
        "package stuck", "customs fee", "delivery failed",
        "virus", "hacked", "security alert",
        "bitcoin", "crypto", "airdrop", "free coins"
    ]
    
    found = [kw for kw in suspicious_keywords if kw in message_lower]
    return found


def aggregate_intelligence(messages: List[Dict]) -> Dict[str, List[str]]:
    """
    Aggregate intelligence from multiple messages.
    
    Args:
        messages: List of message dictionaries with 'intelligence' key
        
    Returns:
        Combined intelligence dictionary
    """
    aggregated = {
        "phone_numbers": [],
        "upi_ids": [],
        "bank_accounts": [],
        "ifsc_codes": [],
        "emails": [],
        "urls": [],
        "pan_cards": [],
        "aadhar_numbers": [],
        "amounts": [],
        "crypto_addresses": [],
        "keywords": []
    }
    
    for msg in messages:
        intel = msg.get("intelligence", {})
        for key in aggregated:
            aggregated[key].extend(intel.get(key, []))
    
    # Deduplicate
    for key in aggregated:
        aggregated[key] = list(set(aggregated[key]))
    
    return aggregated


def has_payment_info(intelligence: Dict) -> bool:
    """Check if intelligence contains payment information."""
    return bool(
        intelligence.get("upi_ids") or 
        intelligence.get("bank_accounts") or
        intelligence.get("crypto_addresses")
    )


def has_contact_info(intelligence: Dict) -> bool:
    """Check if intelligence contains contact information."""
    return bool(
        intelligence.get("phone_numbers") or 
        intelligence.get("emails")
    )
