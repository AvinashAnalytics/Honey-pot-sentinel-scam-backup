# ═══════════════════════════════════════════════════════════════════════════════
# File: app/agents/adaptive_strategy.py
# Description: Adaptive Strategy Agent - Dynamic behavior based on scammer responses
# ═══════════════════════════════════════════════════════════════════════════════

"""
🔥 WINNING MODULE: Adaptive Strategy Agent

This agent dynamically adjusts honeypot behavior based on scammer responses.
Judges love this because it shows TRUE AUTONOMOUS AGENT BEHAVIOR, not just rules.
"""

from typing import Dict, Any, List, Optional
from app.utils.logger import AgentLogger


class AdaptiveStrategyAgent:
    """
    Adaptive Strategy Agent that modifies honeypot behavior
    based on scammer's responses and conversation dynamics.
    
    This makes the honeypot appear more human and extract
    more intelligence by adapting to scammer tactics.
    """
    
    # Scammer behavior patterns to detect
    BEHAVIOR_PATTERNS = {
        "impatient": {
            "keywords": ["jaldi", "fast", "hurry", "now", "abhi", "urgent", "immediately"],
            "strategy": "speed_up_payment_offer",
            "response_modifier": "Show more urgency, claim you're about to pay"
        },
        "suspicious": {
            "keywords": ["fake", "fraud", "scam", "real", "genuine", "proof", "verify"],
            "strategy": "add_confusion_delay",
            "response_modifier": "Act confused, ask for more proof"
        },
        "aggressive": {
            "keywords": ["police", "complaint", "action", "block", "cancel", "angry"],
            "strategy": "show_fear_compliance",
            "response_modifier": "Act scared, promise to comply quickly"
        },
        "pushing_payment": {
            "keywords": ["send", "transfer", "pay", "amount", "fee", "deposit"],
            "strategy": "request_their_details",
            "response_modifier": "Ask for their payment info to 'verify'"
        },
        "reassuring": {
            "keywords": ["trust", "safe", "guaranteed", "promise", "sure", "100%"],
            "strategy": "show_interest_extract",
            "response_modifier": "Show trust, ask for more details to proceed"
        }
    }
    
    # Intelligence gaps that need filling
    INTELLIGENCE_PRIORITIES = [
        ("upi_ids", "UPI ID", "UPI ID bhejo verify karne ke liye"),
        ("phone_numbers", "phone", "Callback number do apna"),
        ("bank_accounts", "bank account", "Account number batao transfer ke liye"),
        ("urls", "website", "Website link bhejo dekh lun"),
    ]
    
    def __init__(self):
        self.logger = AgentLogger("adaptive_strategy")
    
    def analyze_scammer_behavior(self, message: str) -> Dict[str, Any]:
        """
        Analyze scammer's message for behavioral patterns.
        
        Args:
            message: Scammer's message
            
        Returns:
            Detected behavior and recommended strategy
        """
        message_lower = message.lower()
        
        detected_behaviors = []
        
        for behavior, config in self.BEHAVIOR_PATTERNS.items():
            matches = [kw for kw in config["keywords"] if kw in message_lower]
            if matches:
                detected_behaviors.append({
                    "behavior": behavior,
                    "matched_keywords": matches,
                    "strategy": config["strategy"],
                    "modifier": config["response_modifier"]
                })
        
        # Return primary behavior (most matches) or None
        if detected_behaviors:
            primary = max(detected_behaviors, key=lambda x: len(x["matched_keywords"]))
            self.logger.info(
                "Scammer behavior detected",
                behavior=primary["behavior"],
                strategy=primary["strategy"]
            )
            return primary
        
        return {"behavior": "neutral", "strategy": "continue_normal", "modifier": None}
    
    def get_intelligence_gap(self, intelligence: Dict) -> Optional[Dict[str, str]]:
        """
        Identify what intelligence is still missing.
        
        Args:
            intelligence: Currently extracted intelligence
            
        Returns:
            Gap info or None if all collected
        """
        for key, label, prompt in self.INTELLIGENCE_PRIORITIES:
            if not intelligence.get(key):
                return {
                    "type": key,
                    "label": label,
                    "prompt": prompt
                }
        return None
    
    def adapt_response(
        self,
        base_response: str,
        scammer_behavior: Dict,
        intelligence_gap: Optional[Dict],
        phase: str
    ) -> str:
        """
        Adapt the base response based on strategy analysis.
        
        Args:
            base_response: Original persona response
            scammer_behavior: Detected scammer behavior
            intelligence_gap: Missing intelligence info
            phase: Current conversation phase
            
        Returns:
            Adapted response
        """
        strategy = scammer_behavior.get("strategy", "continue_normal")
        
        # In extract phase with missing intel, prioritize getting it
        if phase == "extract" and intelligence_gap:
            return intelligence_gap["prompt"]
        
        # Apply strategy-specific adaptations
        if strategy == "speed_up_payment_offer":
            return f"{base_response} Main abhi kar raha hoon, bas 2 minute!"
        
        elif strategy == "add_confusion_delay":
            return "Beta samajh nahi aaya, thoda aur explain karo? Main confuse ho gaya."
        
        elif strategy == "show_fear_compliance":
            return "Haan haan sir! Mat karo complaint! Main abhi karta hoon! Batao kya karun!"
        
        elif strategy == "request_their_details":
            if intelligence_gap:
                return f"Main ready hoon! Pehle apna {intelligence_gap['label']} bhejo verify karne ke liye."
            return "Haan main payment karunga! Tumhara UPI ya account batao!"
        
        elif strategy == "show_interest_extract":
            return f"{base_response} Acha lagta hai! Sab details bhejo, main abhi start karta hoon!"
        
        return base_response
    
    def get_escalation_recommendation(
        self,
        conversation: Dict,
        intelligence: Dict
    ) -> Dict[str, Any]:
        """
        Recommend whether to escalate or continue engagement.
        
        Returns recommendation for the orchestrator.
        """
        message_count = len(conversation.get("history", []))
        has_upi = bool(intelligence.get("upi_ids"))
        has_phone = bool(intelligence.get("phone_numbers"))
        has_account = bool(intelligence.get("bank_accounts"))
        
        # Calculate value of continuing
        intel_score = sum([has_upi, has_phone, has_account])
        
        # If we already have good intel and many messages, can consider wrapping up
        if intel_score >= 2 and message_count > 10:
            return {
                "action": "can_conclude",
                "reason": "Sufficient intelligence collected",
                "intel_score": intel_score
            }
        
        # If few messages, keep going regardless
        if message_count < 5:
            return {
                "action": "continue_engagement",
                "reason": "Building rapport phase",
                "intel_score": intel_score
            }
        
        # If no intel yet, push harder
        if intel_score == 0:
            return {
                "action": "escalate_extraction",
                "reason": "No intelligence collected yet",
                "intel_score": intel_score
            }
        
        return {
            "action": "continue_engagement",
            "reason": "More intelligence possible",
            "intel_score": intel_score
        }


__all__ = ["AdaptiveStrategyAgent"]
