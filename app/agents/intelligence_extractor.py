# ═══════════════════════════════════════════════════════════════════════════════
# File: app/agents/intelligence_extractor.py
# Description: Intelligence extraction agent
# ═══════════════════════════════════════════════════════════════════════════════

"""Intelligence Extraction Agent for scam data gathering."""

from typing import Dict, List, Any
from app.utils.extractors import extract_all, aggregate_intelligence, has_payment_info, has_contact_info
from app.utils.logger import AgentLogger


class IntelligenceExtractor:
    """
    Agent for extracting actionable intelligence from scam messages.
    
    Extracts:
    - Phone numbers (Indian format)
    - UPI IDs (all major providers)
    - Bank account numbers
    - IFSC codes
    - Emails and URLs
    - PAN and Aadhar numbers
    - Cryptocurrency addresses
    """
    
    def __init__(self):
        self.logger = AgentLogger("intelligence_extractor")
    
    def extract(self, message: str) -> Dict[str, List[str]]:
        """
        Extract all intelligence from a single message.
        
        Args:
            message: Message to analyze
            
        Returns:
            Dictionary with extracted entities
        """
        intelligence = extract_all(message)
        
        # Log what was found
        found = {k: v for k, v in intelligence.items() if v}
        if found:
            self.logger.info("Intelligence extracted", 
                           types=list(found.keys()),
                           count=sum(len(v) for v in found.values()))
        
        return intelligence
    
    def extract_from_conversation(
        self,
        messages: List[Dict]
    ) -> Dict[str, List[str]]:
        """
        Aggregate intelligence from entire conversation.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            Aggregated intelligence
        """
        return aggregate_intelligence(messages)
    
    def has_payment_info(self, intelligence: Dict) -> bool:
        """Check if payment information was extracted."""
        return has_payment_info(intelligence)
    
    def has_contact_info(self, intelligence: Dict) -> bool:
        """Check if contact information was extracted."""
        return has_contact_info(intelligence)
    
    def get_priority_intel(self, intelligence: Dict) -> Dict[str, List[str]]:
        """
        Get high-priority intelligence for law enforcement.
        
        Returns only actionable items: UPI, phone, bank accounts, URLs
        """
        return {
            "upi_ids": intelligence.get("upi_ids", []),
            "phone_numbers": intelligence.get("phone_numbers", []),
            "bank_accounts": intelligence.get("bank_accounts", []),
            "urls": intelligence.get("urls", [])
        }
    
    def get_intelligence_summary(self, intelligence: Dict) -> str:
        """Get human-readable summary of intelligence."""
        parts = []
        
        if intelligence.get("phone_numbers"):
            parts.append(f"📞 Phones: {', '.join(intelligence['phone_numbers'])}")
        if intelligence.get("upi_ids"):
            parts.append(f"💳 UPIs: {', '.join(intelligence['upi_ids'])}")
        if intelligence.get("bank_accounts"):
            parts.append(f"🏦 Accounts: {', '.join(intelligence['bank_accounts'])}")
        if intelligence.get("urls"):
            parts.append(f"🔗 URLs: {', '.join(intelligence['urls'][:3])}")
        
        return "\n".join(parts) if parts else "No intelligence extracted yet"


__all__ = ["IntelligenceExtractor"]
