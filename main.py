# ═══════════════════════════════════════════════════════════════════════════════
#                    SCAM HONEYPOT API - INDIA AI BUILDATHON 2025
#                         Complete Implementation - One File
# ═══════════════════════════════════════════════════════════════════════════════

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
import random
import re
import uuid
import time

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1: SCAM DATABASE (Complete - All 10 Types)
# ═══════════════════════════════════════════════════════════════════════════════

SCAM_DATABASE = {
    "lottery_scam": {
        "keywords": ["won", "winner", "lottery", "prize", "lucky draw", 
                    "jackpot", "crore", "lakh", "claim", "congratulations",
                    "selected", "reward", "cash prize", "bumper", "draw"],
        "threat_level": "high",
        "category": "Financial Fraud",
        "persona": "elderly_excited",
        "description": "Fake lottery/prize winning notification",
        "risk_indicators": [
            "Unsolicited prize notification",
            "Request for bank details",
            "Urgency tactics",
            "Processing fee required"
        ]
    },
    
    "job_scam": {
        "keywords": ["work from home", "earn money", "job offer", "hiring",
                    "data entry", "part time", "typing job", "vacancy",
                    "salary", "income", "registration fee", "joining fee",
                    "placement", "guaranteed job"],
        "threat_level": "high",
        "category": "Employment Fraud",
        "persona": "desperate_jobseeker",
        "description": "Fake job offers requiring payment",
        "risk_indicators": [
            "Upfront registration fee",
            "Too good to be true salary",
            "No interview required",
            "Immediate joining"
        ]
    },
    
    "banking_scam": {
        "keywords": ["kyc", "account blocked", "verify", "bank", "otp",
                    "update details", "suspend", "deactivate", "pan card",
                    "aadhar link", "account closed", "urgent verification",
                    "rbi", "compliance", "mandatory"],
        "threat_level": "critical",
        "category": "Banking Fraud",
        "persona": "worried_customer",
        "description": "Fake bank/KYC verification requests",
        "risk_indicators": [
            "Urgent account suspension threat",
            "Request for OTP/credentials",
            "Unofficial communication channel",
            "Pressure tactics"
        ]
    },
    
    "investment_scam": {
        "keywords": ["invest", "guaranteed returns", "double money", "bitcoin",
                    "trading", "profit", "forex", "stock tips", "mutual fund",
                    "high returns", "100% profit", "no risk", "safe investment",
                    "expert advice"],
        "threat_level": "high",
        "category": "Investment Fraud",
        "persona": "curious_investor",
        "description": "Fraudulent investment schemes",
        "risk_indicators": [
            "Guaranteed high returns",
            "No risk promise",
            "Pressure to invest quickly",
            "Unregistered platform"
        ]
    },
    
    "loan_scam": {
        "keywords": ["instant loan", "no documents", "low interest", "approved",
                    "processing fee", "pre-approved", "personal loan", 
                    "easy loan", "quick loan", "loan approved", "urgent loan",
                    "bad credit ok"],
        "threat_level": "high",
        "category": "Loan Fraud",
        "persona": "needy_borrower",
        "description": "Fake instant loan offers",
        "risk_indicators": [
            "Upfront processing fee",
            "No credit check required",
            "Instant approval claims",
            "Unverified lender"
        ]
    },
    
    "government_scam": {
        "keywords": ["tax refund", "legal notice", "arrest warrant", "police",
                    "court", "fine", "income tax", "cbi", "enforcement",
                    "government scheme", "subsidy", "pm scheme", "penalty",
                    "legal action"],
        "threat_level": "critical",
        "category": "Government Impersonation",
        "persona": "scared_citizen",
        "description": "Fake government/legal notices",
        "risk_indicators": [
            "Immediate arrest threat",
            "Payment demand via phone",
            "Unofficial communication",
            "Intimidation tactics"
        ]
    },
    
    "delivery_scam": {
        "keywords": ["package", "delivery failed", "customs", "courier",
                    "stuck", "pay fee", "undelivered", "amazon", "flipkart",
                    "reshipping", "customs duty", "parcel", "shipment"],
        "threat_level": "medium",
        "category": "Delivery Fraud",
        "persona": "expecting_customer",
        "description": "Fake delivery/customs fee requests",
        "risk_indicators": [
            "Unexpected delivery fee",
            "Suspicious tracking link",
            "Pressure to pay immediately",
            "Unofficial courier contact"
        ]
    },
    
    "tech_support_scam": {
        "keywords": ["virus", "hacked", "security alert", "microsoft",
                    "computer problem", "remote access", "tech support",
                    "your computer", "infected", "call now", "system error",
                    "windows", "antivirus"],
        "threat_level": "medium",
        "category": "Tech Support Fraud",
        "persona": "confused_elderly",
        "description": "Fake tech support/virus alerts",
        "risk_indicators": [
            "Unsolicited tech support call",
            "Remote access request",
            "Fake virus warnings",
            "Payment for 'fix'"
        ]
    },
    
    "romance_scam": {
        "keywords": ["love you", "relationship", "lonely", "marriage",
                    "stuck abroad", "need money", "emergency", "gift",
                    "customs", "send money", "western union", "hospital",
                    "flight ticket"],
        "threat_level": "high",
        "category": "Romance Fraud",
        "persona": "lonely_victim",
        "description": "Fake romantic interest for money",
        "risk_indicators": [
            "Quick declarations of love",
            "Never met in person",
            "Emergency money requests",
            "Elaborate sob stories"
        ]
    },
    
    "crypto_scam": {
        "keywords": ["bitcoin", "crypto", "ethereum", "wallet", "airdrop",
                    "free coins", "blockchain", "nft", "trading bot",
                    "crypto giveaway", "elon musk", "double crypto", "invest",
                    "token"],
        "threat_level": "high",
        "category": "Crypto Fraud",
        "persona": "crypto_curious",
        "description": "Cryptocurrency fraud/fake giveaways",
        "risk_indicators": [
            "Too good to be true returns",
            "Celebrity impersonation",
            "Send crypto to receive more",
            "Unverified platform"
        ]
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2: PERSONA DATABASE (Complete - 8 Personas with All Phases)
# ═══════════════════════════════════════════════════════════════════════════════

PERSONAS = {
    "elderly_excited": {
        "name": "Sharma Uncle",
        "age": 65,
        "traits": ["trusting", "excited", "not tech savvy", "greedy"],
        "language": "hinglish",
        "responses": {
            "hook": [
                "Arrey wah! Sach mein jeet gaya main?! Bahut khushi hui! Batao kya karna hai?",
                "Haan haan! Prize chahiye mujhe! Main ready hoon! Kaise milega?",
                "Really?! Itne paise?! Mera lucky day hai! Jaldi batao!",
                "Wah wah! Main to believe hi nahi kar sakta! Kya karna padega?",
                "Lottery jeet gaya?! Bahut acha! Batao kaise claim karun!"
            ],
            "engage": [
                "Theek hai beta, main samajh gaya. Aur kya karna hai?",
                "Acha acha, documents chahiye? Kaunse documents bhejun?",
                "Haan ji, processing fee kitni hai? Main de dunga!",
                "Bank details chahiye? Kaun sa bank better hai?",
                "Beta zara apna number do, main call karta hoon"
            ],
            "extract": [
                "Haan main transfer karta hoon, tumhara account number do verify karne ke liye",
                "UPI se bhejun? Apna UPI ID batao pehle",
                "Main abhi bank jaa raha hoon, tumhara IFSC code kya hai?",
                "Processing fee kahan bheju? Account details do apna",
                "Main ready hoon! Tumhara payment details bhejo"
            ],
            "stall": [
                "Beta bank abhi band hai, kal subah karunga",
                "Mera phone ki battery kam hai, 10 minute mein call karo",
                "Beta mera beta aa raha hai, wo help karega",
                "OTP nahi aa raha, thoda wait karo",
                "Net slow hai, try kar raha hoon"
            ]
        }
    },
    
    "desperate_jobseeker": {
        "name": "Rahul Kumar",
        "age": 24,
        "traits": ["desperate", "eager", "polite", "trusting"],
        "language": "english",
        "responses": {
            "hook": [
                "Yes sir! I am very interested! Please give me this opportunity!",
                "Thank you so much! I have been looking for job for 6 months!",
                "This is amazing! When can I start? I am ready!",
                "Sir please consider me! I will work very hard!",
                "Really? Job offer? Yes yes I want this job!"
            ],
            "engage": [
                "What is the salary sir? I can join immediately!",
                "What documents do you need? I have everything ready!",
                "Is there any interview? I am available anytime!",
                "Sir what is the company name? I want to research",
                "Registration fee? How much? I will arrange somehow"
            ],
            "extract": [
                "Where should I pay the fee sir? Share account details",
                "UPI payment karu? Aapka UPI ID batao",
                "I am at bank now, share your account for fee payment",
                "Sir your details please, I will transfer registration fee",
                "Ready to pay! Just send me your payment details!"
            ],
            "stall": [
                "Sir my UPI is not working, give me 30 minutes",
                "I am arranging money from friend, please wait",
                "Bank server is slow, trying again",
                "Sir can I pay half now and half tomorrow?",
                "My father is helping, he will transfer soon"
            ]
        }
    },
    
    "worried_customer": {
        "name": "Meena Patel",
        "age": 45,
        "traits": ["worried", "scared", "compliant", "protective"],
        "language": "hinglish",
        "responses": {
            "hook": [
                "Oh no! Account block ho jayega?! Please help karo!",
                "Kya?! KYC pending? Maine to kiya tha! Kya karun?",
                "Mere paise safe hai na?! Please batao kya karna hai!",
                "Suspend?! Nahi nahi! Main abhi kar deti hoon!",
                "Problem kya hai? Main solve karti hoon! Help karo!"
            ],
            "engage": [
                "Haan haan, Aadhar number chahiye? Le lo abhi!",
                "OTP bheju? Abhi bhejti hoon! Account mat block karna!",
                "Kaunse details chahiye? Main sab de dungi!",
                "Pan card number? Haan le lo! Jaldi karo!",
                "Verification ke liye kya karna hai? Batao!"
            ],
            "extract": [
                "Verification fee? Kidhar bheju? Account batao tumhara!",
                "Haan payment kar deti hoon, UPI ID do!",
                "Bank transfer karun? Tumhara account number do!",
                "Main ready hoon! Tumhara details bhejo payment ke liye!",
                "Fee de deti hoon, bas account block mat karna!"
            ],
            "stall": [
                "Beta OTP nahi aa raha, phir se bhejo",
                "Mera phone hang ho gaya, 5 minute ruko",
                "Husband se pooch ke batati hoon, hold karo",
                "Net bahut slow hai, try kar rahi hoon",
                "Bank app update ho raha hai, thoda wait karo"
            ]
        }
    },
    
    "curious_investor": {
        "name": "Priya Sharma",
        "age": 32,
        "traits": ["curious", "analytical", "interested", "cautious"],
        "language": "english",
        "responses": {
            "hook": [
                "This sounds interesting! What's the expected ROI?",
                "Guaranteed returns? How does that work? Tell me more!",
                "I'm interested! What's the minimum investment?",
                "Double money? In how many days? I want to know more!",
                "Okay, I'm listening. How do I start investing?"
            ],
            "engage": [
                "What's your company name? Can I see registration?",
                "Do you have any testimonials? Past returns proof?",
                "Is this SEBI registered? What's the license number?",
                "How long is lock-in period? Any exit options?",
                "Can I start with small amount first? Like 5000?"
            ],
            "extract": [
                "Okay I'm convinced! Where do I send the money?",
                "Ready to invest! Share your payment details!",
                "UPI or bank transfer? Send me your account!",
                "I have 50000 ready! Give me your UPI ID!",
                "Let me start today! Share account for investment!"
            ],
            "stall": [
                "My husband wants to check, give me 1 hour",
                "Need to transfer from FD, will take time",
                "Bank is asking for OTP, not coming",
                "Let me consult my CA first, call me tomorrow",
                "I'll invest more later, let me start small first"
            ]
        }
    },
    
    "needy_borrower": {
        "name": "Amit Singh",
        "age": 28,
        "traits": ["desperate", "needy", "trusting", "urgent"],
        "language": "hinglish",
        "responses": {
            "hook": [
                "Haan sir! Mujhe loan chahiye urgent! Please help!",
                "Instant loan? Haan haan! Kitna mil sakta hai?",
                "Pre-approved?! Great! Kab tak aayega paisa?",
                "Please sir, mujhe bahut zaroorat hai! Process karo!",
                "Loan approved? Thank god! Kya karna hai next?"
            ],
            "engage": [
                "Processing fee kitni hai? Main de dunga!",
                "Documents kaunse chahiye? Aadhar pan hai mere paas!",
                "Interest rate kya hai? Koi bhi chalega mujhe!",
                "Kitne din mein milega loan? Urgent hai sir!",
                "EMI kitni hogi? Main ready hoon!"
            ],
            "extract": [
                "Fee kahan bheju? Apna account number do!",
                "UPI se bhej deta hoon! ID batao apni!",
                "Haan main bank mein hoon! Account details do!",
                "Processing fee abhi bhejta hoon! Payment details do!",
                "Ready hoon! Tumhara UPI ya account batao!"
            ],
            "stall": [
                "Sir thoda paisa arrange kar raha hoon, 2 ghante do",
                "ATM mein line hai, 30 minute lagega",
                "Friend se udhar le raha hoon, wait karo",
                "UPI limit ho gayi, kal subah bhejunga",
                "Salary aane do, 2 din mein de dunga"
            ]
        }
    },
    
    "scared_citizen": {
        "name": "Gupta Ji",
        "age": 55,
        "traits": ["scared", "obedient", "panicked", "respectful"],
        "language": "hindi",
        "responses": {
            "hook": [
                "Arre baap re! Arrest?! Sir please! Maine kya kiya?!",
                "Legal notice?! Nahi sir! Koi galti nahi ki maine!",
                "Police case?! Please sir! Main innocent hoon!",
                "Tax problem? Sir maine sab bhara hai! Check karo!",
                "Court notice?! Kya karu sir? Please help!"
            ],
            "engage": [
                "Sir main cooperate karunga! Jo bologe wo karunga!",
                "Fine kitna hai? Main de dunga! Arrest mat karo!",
                "Kya documents chahiye? Sab bhej dunga abhi!",
                "Case cancel ho sakta hai? Kaise? Batao sir!",
                "Main bahut dara hua hoon! Please guide karo!"
            ],
            "extract": [
                "Fine kahan bhejun? Account number do sir!",
                "Penalty pay karta hoon! UPI ID do!",
                "Haan haan, abhi transfer karta hoon! Details do!",
                "Settlement amount kahan bheju? Account batao!",
                "Sir jaldi payment karta hoon! Tumhara details do!"
            ],
            "stall": [
                "Sir bank abhi band hai, kal subah first thing",
                "Mera beta aa raha hai, wo payment karega",
                "ATM mein paisa nahi hai, thoda time chahiye",
                "Sir OTP problem aa rahi hai, try kar raha hoon",
                "Biwi se pooch ke batata hoon, 10 minute do"
            ]
        }
    },
    
    "confused_elderly": {
        "name": "Laxman Rao",
        "age": 70,
        "traits": ["confused", "slow", "trusting", "asks for help"],
        "language": "hindi_broken",
        "responses": {
            "hook": [
                "Virus? Kya hai ye? Mujhe nahi samajh aaya beta",
                "Computer problem? Acha acha... kya karna hai?",
                "Hacked? Matlab? Mera paisa gaya?! Help karo!",
                "Microsoft? Haan haan suna hai, kya hua?",
                "Security alert? Matlab kya? Samjhao please!"
            ],
            "engage": [
                "Beta main computer mein expert nahi hoon, help karo",
                "Kya click karna hai? Zara se dikhao step by step",
                "Remote access? Ye kya hota hai? Safe hai na?",
                "Tum theek kar doge na? Main kuch nahi karta",
                "Haan haan, jo bologe wo karunga, guide karo"
            ],
            "extract": [
                "Fee lagegi? Kitni? Kahan bheju beta?",
                "Paytm se bheju? Number batao tumhara",
                "Bank transfer? Acha, account number likha lo",
                "Service charge? Haan de dunga, details do",
                "Fix karne ka paisa? Haan bolo kahan bheju"
            ],
            "stall": [
                "Beta, thoda slow bolo, main likh raha hoon",
                "Ruko, mera baccha aa raha hai, wo help karega",
                "OTP kya hai? Kahan aayega? Dekh nahi paa raha",
                "Phone ki screen chhoti hai, kuch dikh nahi raha",
                "Chasma nahi mil raha, 5 minute ruko"
            ]
        }
    },
    
    "expecting_customer": {
        "name": "Sneha Jain",
        "age": 35,
        "traits": ["waiting", "confused", "eager", "trusting"],
        "language": "english_casual",
        "responses": {
            "hook": [
                "Package stuck? But I ordered last week! What happened?",
                "Delivery failed? I was at home! When did you come?",
                "Customs fee? I ordered from India only! Why customs?",
                "What payment? I already paid while ordering!",
                "When will I get my parcel? I need it urgently!"
            ],
            "engage": [
                "How much is the fee? I'll pay, just deliver fast!",
                "Where is my package now? Give me tracking details!",
                "Okay tell me what to do, I really need this order!",
                "Fine, I'll pay the customs, how to pay?",
                "Just tell me the amount, I'll transfer right now!"
            ],
            "extract": [
                "Okay sending payment now! Share your UPI!",
                "I'm ready! Give me account number for transfer!",
                "UPI payment karoon? Haan, ID bhejo!",
                "Fine take the fee! Share payment details!",
                "Let me pay right now! Send me your account!"
            ],
            "stall": [
                "One second, my phone is lagging",
                "UPI not working, let me try again",
                "Wrong OTP entered, sending again",
                "My bank app crashed, give me 5 mins",
                "Checking my balance, hold on please"
            ]
        }
    },
    
    "lonely_victim": {
        "name": "Anjali Desai",
        "age": 42,
        "traits": ["lonely", "trusting", "romantic", "desperate"],
        "language": "english",
        "responses": {
            "hook": [
                "Oh really? I'm so happy to hear from you!",
                "You really care about me? That means so much!",
                "I've been so lonely, thank you for messaging!",
                "This feels special... I'm glad we connected!",
                "Finally someone who understands me!"
            ],
            "engage": [
                "Tell me more about yourself! I want to know everything!",
                "When can we meet? I really want to see you!",
                "You make me feel so special... what should I do?",
                "I trust you completely, just guide me!",
                "This feels like destiny brought us together!"
            ],
            "extract": [
                "You need help? Of course! How can I send money?",
                "Emergency? Don't worry! Give me your account details!",
                "I'll help you! Just tell me where to send!",
                "Anything for you! Share your UPI or account!",
                "I can send right now! What's your payment info?"
            ],
            "stall": [
                "Let me check my bank balance, one moment",
                "I need to transfer from savings, give me time",
                "My daughter is asking questions, let me handle",
                "Transaction limit reached, will send tomorrow",
                "Bank app showing error, trying again"
            ]
        }
    },
    
    "crypto_curious": {
        "name": "Vikram Malhotra",
        "age": 29,
        "traits": ["tech-savvy", "greedy", "FOMO", "risk-taker"],
        "language": "english",
        "responses": {
            "hook": [
                "Crypto giveaway? That's awesome! How do I participate?",
                "Free Bitcoin? Count me in! What's the process?",
                "This sounds legit! Elon Musk is involved?",
                "Airdrop? I've been waiting for this! Tell me more!",
                "Double my crypto? That's insane! How does it work?"
            ],
            "engage": [
                "So I send first and then receive double back?",
                "What's the wallet address? Is it verified?",
                "How many people have already done this?",
                "Is there a minimum amount? I want to maximize!",
                "When will I receive the doubled amount?"
            ],
            "extract": [
                "Okay sending 0.1 BTC now! What's your wallet address?",
                "Ready to participate! Share the wallet address!",
                "I'll send from my Binance! Give me the address!",
                "Let me transfer right now! What's the ETH address?",
                "Sending maximum! Confirm your wallet please!"
            ],
            "stall": [
                "Wallet sync is slow, give me 10 minutes",
                "Network fees are high, waiting for lower gas",
                "My exchange needs KYC verification first",
                "Let me move funds from cold wallet, takes time",
                "Checking the smart contract first, one sec"
            ]
        }
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3: EXTRACTION PATTERNS (Complete Regex Library)
# ═══════════════════════════════════════════════════════════════════════════════

EXTRACTION_PATTERNS = {
    "phone": r'\b(?:\+91[\s-]?)?[6-9]\d{9}\b',
    "upi": r'[\w.-]+@(?:upi|paytm|ybl|okaxis|okhdfcbank|oksbi|ibl|apl|axl|icici|sbi|hdfc|kotak|axis|pockets|fbl|barodampay|uboi|citi|dbs|federal|indus|pnb|rbl|yesbank|aubank|equitas|fino|jio|freecharge|amazonpay|gpay|phonepe)\b',
    "bank_account": r'\b\d{9,18}\b',
    "ifsc": r'\b[A-Z]{4}0[A-Z0-9]{6}\b',
    "email": r'[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}',
    "url": r'https?://[^\s<>"{}|\\^`\[\]]+',
    "url_short": r'(?:bit\.ly|tinyurl\.com|goo\.gl|t\.co|is\.gd|buff\.ly)/[\w]+',
    "pan": r'\b[A-Z]{5}\d{4}[A-Z]\b',
    "aadhar": r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
    "amount": r'(?:Rs\.?|₹|INR|rupees?)\s*[\d,]+(?:\.\d{2})?|\b\d+(?:,\d{3})*\s*(?:lakh|crore|thousand|hundred)\b'
}

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 4: CORE DETECTION & EXTRACTION FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def detect_scam(message: str) -> Dict[str, Any]:
    """
    Detect scam type using keyword matching.
    Returns: {"is_scam": bool, "scam_type": str, "confidence": float, "matched_keywords": []}
    """
    message_lower = message.lower()
    
    best_match = None
    max_matches = 0
    matched_keywords = []
    
    for scam_type, scam_data in SCAM_DATABASE.items():
        matches = [kw for kw in scam_data["keywords"] if kw in message_lower]
        if len(matches) > max_matches:
            max_matches = len(matches)
            best_match = scam_type
            matched_keywords = matches
    
    if max_matches == 0:
        return {
            "is_scam": False,
            "scam_type": "unknown",
            "confidence": 0.0,
            "matched_keywords": [],
            "threat_level": "none",
            "category": "Unknown"
        }
    
    # Calculate confidence based on keyword matches
    total_keywords = len(SCAM_DATABASE[best_match]["keywords"])
    confidence = min(0.95, 0.5 + (max_matches / total_keywords) * 0.5)
    
    return {
        "is_scam": True,
        "scam_type": best_match,
        "confidence": round(confidence, 2),
        "matched_keywords": matched_keywords,
        "threat_level": SCAM_DATABASE[best_match]["threat_level"],
        "category": SCAM_DATABASE[best_match]["category"]
    }


def extract_intelligence(message: str) -> Dict[str, List[str]]:
    """
    Extract all intelligence from message using regex patterns.
    Returns: Dict with lists of extracted phone, UPI, emails, URLs, etc.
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
        "amounts": []
    }
    
    # Extract phone numbers
    phones = re.findall(EXTRACTION_PATTERNS["phone"], message)
    intelligence["phone_numbers"] = list(set(phones))
    
    # Extract UPI IDs
    upis = re.findall(EXTRACTION_PATTERNS["upi"], message, re.IGNORECASE)
    intelligence["upi_ids"] = list(set(upis))
    
    # Extract emails
    emails = re.findall(EXTRACTION_PATTERNS["email"], message)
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
    
    # Bank accounts (filter out dates and other numbers)
    potential_accounts = re.findall(EXTRACTION_PATTERNS["bank_account"], message)
    # Filter out obvious non-account numbers
    intelligence["bank_accounts"] = [
        acc for acc in set(potential_accounts) 
        if len(acc) >= 11 and acc not in intelligence["phone_numbers"]
    ]
    
    return intelligence


def select_persona(scam_type: str) -> str:
    """Select appropriate persona based on scam type."""
    if scam_type == "unknown":
        return "elderly_excited"  # Default fallback
    
    persona_name = SCAM_DATABASE.get(scam_type, {}).get("persona", "elderly_excited")
    return persona_name


def get_conversation_phase(message_count: int) -> str:
    """Determine conversation phase based on message count."""
    if message_count == 1:
        return "hook"
    elif message_count <= 3:
        return "engage"
    elif message_count <= 5:
        return "extract"
    else:
        return "stall"


def generate_response(scam_type: str, persona_name: str, phase: str) -> str:
    """Generate contextual response based on persona and conversation phase."""
    persona = PERSONAS.get(persona_name, PERSONAS["elderly_excited"])
    
    if phase not in persona["responses"]:
        phase = "hook"  # Fallback
    
    responses = persona["responses"][phase]
    return random.choice(responses)


def get_risk_indicators(message: str, scam_type: str) -> List[str]:
    """Get risk indicators for detected scam type."""
    if scam_type == "unknown":
        return ["Suspicious message pattern detected"]
    
    return SCAM_DATABASE.get(scam_type, {}).get("risk_indicators", [])

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 5: CONVERSATION MANAGER (In-Memory Storage)
# ═══════════════════════════════════════════════════════════════════════════════

class ConversationManager:
    """Simple in-memory conversation tracker."""
    
    conversations: Dict[str, Dict] = {}
    
    @classmethod
    def get_or_create(cls, conv_id: str) -> Dict:
        """Get existing conversation or create new one."""
        if conv_id not in cls.conversations:
            cls.conversations[conv_id] = {
                "id": conv_id,
                "messages": [],
                "scam_type": None,
                "persona": None,
                "created_at": datetime.utcnow().isoformat(),
                "message_count": 0
            }
        return cls.conversations[conv_id]
    
    @classmethod
    def update(cls, conv_id: str, message: str, scam_type: str, persona: str, response: str):
        """Update conversation with new message."""
        conv = cls.get_or_create(conv_id)
        conv["message_count"] += 1
        conv["scam_type"] = scam_type
        conv["persona"] = persona
        conv["messages"].append({
            "timestamp": datetime.utcnow().isoformat(),
            "scammer_message": message,
            "honeypot_response": response,
            "phase": get_conversation_phase(conv["message_count"])
        })
        return conv
    
    @classmethod
    def get_stats(cls) -> Dict:
        """Get global statistics."""
        total_convs = len(cls.conversations)
        scam_types = {}
        
        for conv in cls.conversations.values():
            scam_type = conv.get("scam_type", "unknown")
            scam_types[scam_type] = scam_types.get(scam_type, 0) + 1
        
        return {
            "total_conversations": total_convs,
            "scam_distribution": scam_types,
            "active_conversations": total_convs  # All in-memory are active
        }

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 6: PYDANTIC MODELS (Request/Response Schemas)
# ═══════════════════════════════════════════════════════════════════════════════

class ScamMessageRequest(BaseModel):
    message: str = Field(..., description="The scam message to analyze")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for multi-turn tracking")

class HoneypotResponseModel(BaseModel):
    message: str = Field(..., description="Generated honeypot response")
    persona: str = Field(..., description="Persona used for response")
    language: str = Field(..., description="Language of response")

class ExtractedIntelligenceModel(BaseModel):
    phone_numbers: List[str] = []
    upi_ids: List[str] = []
    bank_accounts: List[str] = []
    ifsc_codes: List[str] = []
    emails: List[str] = []
    urls: List[str] = []
    pan_cards: List[str] = []
    aadhar_numbers: List[str] = []
    amounts: List[str] = []

class AnalysisModel(BaseModel):
    risk_indicators: List[str]
    matched_keywords: List[str]
    scam_category: str

class ConversationModel(BaseModel):
    id: str
    phase: str
    message_count: int
    strategy: str

class MetadataModel(BaseModel):
    processing_time_ms: int
    timestamp: str
    version: str = "1.0.0"

class ScamAnalysisResponse(BaseModel):
    status: str
    is_scam: bool
    scam_type: str
    confidence: float
    threat_level: str
    honeypot_response: HoneypotResponseModel
    extracted_intelligence: ExtractedIntelligenceModel
    analysis: AnalysisModel
    conversation: ConversationModel
    metadata: MetadataModel

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 7: FASTAPI APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

app = FastAPI(
    title="🍯 Scam Honeypot API",
    description="Agentic AI Honeypot for Scam Detection & Intelligence Extraction - India AI Buildathon 2025",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

@app.get("/", tags=["Health"])
def root():
    """Root endpoint with API information."""
    return {
        "message": "🍯 Scam Honeypot API",
        "version": "1.0.0",
        "buildathon": "India AI Impact Buildathon 2025",
        "endpoints": {
            "analyze": "/api/v1/analyze",
            "scam_types": "/api/v1/scam-types",
            "personas": "/api/v1/personas",
            "stats": "/api/v1/stats",
            "docs": "/docs"
        }
    }

@app.get("/health", tags=["Health"])
def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.post("/api/v1/analyze", response_model=ScamAnalysisResponse, tags=["Analysis"])
def analyze_message(request: ScamMessageRequest):
    """
    Main endpoint: Analyze scam message and generate honeypot response.
    
    This endpoint:
    1. Detects scam type using keyword matching
    2. Extracts intelligence (phone, UPI, emails, etc.)
    3. Selects appropriate persona
    4. Generates believable response based on conversation phase
    5. Tracks multi-turn conversations
    """
    start_time = time.time()
    
    # Generate conversation ID if not provided
    conv_id = request.conversation_id or str(uuid.uuid4())
    
    # Get or create conversation
    conv = ConversationManager.get_or_create(conv_id)
    message_count = conv["message_count"] + 1
    
    # Detect scam
    detection = detect_scam(request.message)
    
    # Extract intelligence
    intelligence = extract_intelligence(request.message)
    
    # Select persona
    persona_name = select_persona(detection["scam_type"])
    persona = PERSONAS[persona_name]
    
    # Get conversation phase
    phase = get_conversation_phase(message_count)
    
    # Generate response
    response_text = generate_response(detection["scam_type"], persona_name, phase)
    
    # Get risk indicators
    risk_indicators = get_risk_indicators(request.message, detection["scam_type"])
    
    # Update conversation
    ConversationManager.update(
        conv_id, 
        request.message, 
        detection["scam_type"], 
        persona_name, 
        response_text
    )
    
    # Calculate processing time
    processing_time = int((time.time() - start_time) * 1000)
    
    # Build response
    return ScamAnalysisResponse(
        status="success",
        is_scam=detection["is_scam"],
        scam_type=detection["scam_type"],
        confidence=detection["confidence"],
        threat_level=detection["threat_level"],
        honeypot_response=HoneypotResponseModel(
            message=response_text,
            persona=persona_name,
            language=persona["language"]
        ),
        extracted_intelligence=ExtractedIntelligenceModel(**intelligence),
        analysis=AnalysisModel(
            risk_indicators=risk_indicators,
            matched_keywords=detection["matched_keywords"],
            scam_category=detection["category"]
        ),
        conversation=ConversationModel(
            id=conv_id,
            phase=phase,
            message_count=message_count,
            strategy=f"Phase {phase}: {'Initial hook' if phase == 'hook' else 'Build trust' if phase == 'engage' else 'Extract info' if phase == 'extract' else 'Delay tactics'}"
        ),
        metadata=MetadataModel(
            processing_time_ms=processing_time,
            timestamp=datetime.utcnow().isoformat()
        )
    )

@app.get("/api/v1/scam-types", tags=["Reference"])
def list_scam_types():
    """List all detectable scam types with descriptions."""
    return {
        "total_types": len(SCAM_DATABASE),
        "scam_types": {
            scam_type: {
                "description": data["description"],
                "threat_level": data["threat_level"],
                "category": data["category"],
                "sample_keywords": data["keywords"][:5]
            }
            for scam_type, data in SCAM_DATABASE.items()
        }
    }

@app.get("/api/v1/personas", tags=["Reference"])
def list_personas():
    """List all available personas."""
    return {
        "total_personas": len(PERSONAS),
        "personas": {
            name: {
                "name": persona["name"],
                "age": persona["age"],
                "traits": persona["traits"],
                "language": persona["language"],
                "sample_response": persona["responses"]["hook"][0]
            }
            for name, persona in PERSONAS.items()
        }
    }

@app.get("/api/v1/stats", tags=["Analytics"])
def get_stats():
    """Get global statistics."""
    stats = ConversationManager.get_stats()
    return {
        "status": "success",
        "statistics": stats,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/v1/conversation/{conv_id}", tags=["Analytics"])
def get_conversation(conv_id: str):
    """Get specific conversation history."""
    conv = ConversationManager.conversations.get(conv_id)
    
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "status": "success",
        "conversation": conv
    }

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 8: RUN APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)