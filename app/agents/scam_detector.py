# ═══════════════════════════════════════════════════════════════════════════════
# File: app/agents/scam_detector.py
# Description: Scam detection agent with LLM and keyword hybrid detection
# ═══════════════════════════════════════════════════════════════════════════════

"""Scam Detection Agent using hybrid LLM + keyword approach."""

import re
import json
from typing import Dict, Any, List, Optional

from app.core.llm_client import LLMClient
from app.core.prompts import SCAM_DETECTION_PROMPT
from app.config import settings
from app.utils.logger import AgentLogger


# ─────────────────────────────────────────────────────────────────────────────
# SCAM DATABASE (All 10 types)
# ─────────────────────────────────────────────────────────────────────────────

SCAM_DATABASE = {
    "lottery_scam": {
        "keywords": ["won", "winner", "lottery", "prize", "lucky draw", 
                    "jackpot", "crore", "lakh", "claim", "congratulations",
                    "selected", "reward", "cash prize", "bumper", "draw",
                    # Hindi keywords
                    "जीत गया", "इनाम", "लाखों", "करोड़", "बधाई", "विजेता"],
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
                    "placement", "guaranteed job", "online job",
                    # Hindi keywords
                    "नौकरी", "घर बैठे कमाई", "वर्क फ्रॉम होम", "रजिस्ट्रेशन फीस"],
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
                    "rbi", "compliance", "mandatory", "expired",
                    # Hindi keywords
                    "खाता बंद", "केवाईसी", "वेरिफाई", "तुरंत", "अपडेट करें"],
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
                    "expert advice", "insider tips"],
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
                    "bad credit ok", "no cibil"],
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
                    "legal action", "ed", "narcotics"],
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
            "Payment for fix"
        ]
    },
    "romance_scam": {
        "keywords": ["love you", "relationship", "lonely", "marriage",
                    "stuck abroad", "need money", "emergency", "gift",
                    "customs", "send money", "western union", "hospital",
                    "flight ticket", "visa"],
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
                    "crypto giveaway", "elon musk", "double crypto", "token"],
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


class ScamDetector:
    """
    Scam Detection Agent using hybrid approach:
    1. Fast keyword pre-filtering
    2. LLM-based accurate classification
    3. Combined confidence scoring
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client
        self.logger = AgentLogger("scam_detector")
    
    async def detect(self, message: str) -> Dict[str, Any]:
        """
        Detect if message is a scam and classify it.
        
        Args:
            message: The message to analyze
            
        Returns:
            Detection result with is_scam, scam_type, confidence, etc.
        """
        self.logger.debug("Detecting scam", message_length=len(message))
        
        # Step 1: Keyword-based pre-filtering
        keyword_result = self._keyword_detection(message)
        
        # Step 2: LLM detection if enabled and available
        llm_result = None
        if settings.ENABLE_LLM_DETECTION and self.llm_client and self.llm_client.is_available:
            llm_result = await self._llm_detection(message)
        
        # Step 3: Combine results
        if llm_result:
            final_result = self._combine_results(keyword_result, llm_result)
        else:
            final_result = keyword_result
        
        self.logger.info(
            "Scam detected",
            is_scam=final_result["is_scam"],
            scam_type=final_result["scam_type"],
            confidence=final_result["confidence"]
        )
        
        return final_result
    
    def _keyword_detection(self, message: str) -> Dict[str, Any]:
        """Quick keyword-based detection."""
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
                "scam_type": "not_scam",
                "confidence": 0.3,
                "threat_level": "none",
                "category": "Unknown",
                "matched_keywords": [],
                "risk_indicators": [],
                "description": "No scam pattern detected"
            }
        
        # Calculate confidence
        total_keywords = len(SCAM_DATABASE[best_match]["keywords"])
        confidence = min(0.95, 0.5 + (max_matches / total_keywords) * 0.5)
        
        scam_data = SCAM_DATABASE[best_match]
        return {
            "is_scam": True,
            "scam_type": best_match,
            "confidence": round(confidence, 2),
            "threat_level": scam_data["threat_level"],
            "category": scam_data["category"],
            "matched_keywords": matched_keywords,
            "risk_indicators": scam_data["risk_indicators"],
            "description": scam_data["description"],
            "persona": scam_data["persona"]
        }
    
    async def _llm_detection(self, message: str) -> Optional[Dict[str, Any]]:
        """LLM-based detection."""
        try:
            prompt = SCAM_DETECTION_PROMPT.format(message=message)
            response = await self.llm_client.generate(
                prompt=prompt,
                temperature=0.1,
                max_tokens=500
            )
            return self._parse_llm_response(response)
        except Exception as e:
            self.logger.error("LLM detection failed", error=str(e))
            return None
    
    def _parse_llm_response(self, response: str) -> Optional[Dict[str, Any]]:
        """Parse LLM JSON response."""
        try:
            json_match = re.search(r'\{[^{}]*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return {
                    "is_scam": data.get("is_scam", False),
                    "scam_type": data.get("scam_type", "unknown"),
                    "confidence": float(data.get("confidence", 0.5)),
                    "threat_level": data.get("threat_level", "medium"),
                    "risk_indicators": data.get("risk_indicators", [])
                }
        except (json.JSONDecodeError, ValueError) as e:
            self.logger.warning("JSON parse failed", error=str(e))
        return None
    
    def _combine_results(
        self,
        keyword_result: Dict,
        llm_result: Dict
    ) -> Dict[str, Any]:
        """Combine keyword and LLM results."""
        # If LLM is confident, use it
        if llm_result.get("confidence", 0) > 0.7:
            result = {**keyword_result, **llm_result}
            if keyword_result.get("is_scam"):
                result["confidence"] = min(result["confidence"] + 0.1, 0.99)
            return result
        
        # Otherwise, rely on keywords
        return keyword_result
    
    def get_persona_for_scam(self, scam_type: str) -> str:
        """Get recommended persona for scam type."""
        if scam_type in SCAM_DATABASE:
            return SCAM_DATABASE[scam_type].get("persona", "elderly_excited")
        return "elderly_excited"
    
    def get_scam_info(self, scam_type: str) -> Dict[str, Any]:
        """Get information about a scam type."""
        return SCAM_DATABASE.get(scam_type, {})


# Export for import
__all__ = ["ScamDetector", "SCAM_DATABASE"]
