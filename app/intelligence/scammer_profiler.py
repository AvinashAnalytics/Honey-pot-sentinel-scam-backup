# ═══════════════════════════════════════════════════════════════════════════════
# File: app/intelligence/scammer_profiler.py
# Description: 🔥 Scammer Profiling & Behavior Analysis (Enterprise Feature)
# ═══════════════════════════════════════════════════════════════════════════════

"""
Scammer Profiler - Build profiles of scammers for threat intelligence.

This is what enterprise security systems do - profile adversaries based on:
- Language patterns
- Urgency tactics
- Technical sophistication
- Known infrastructure
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import hashlib
import re


class ScammerProfiler:
    """
    Build behavioral profiles of scammers.
    
    Used for:
    - Identifying repeat scammers
    - Understanding adversary TTPs
    - Threat intelligence sharing
    """
    
    def __init__(self):
        self.profiles: Dict[str, Dict] = {}
    
    def generate_scammer_id(self, intelligence: Dict) -> str:
        """
        Generate unique scammer identifier from intelligence.
        
        Links scammers across sessions by their infrastructure.
        """
        # Use phone + UPI as primary identifier
        identifiers = []
        
        for phone in intelligence.get("phone_numbers", []):
            identifiers.append(f"phone:{phone}")
        for upi in intelligence.get("upi_ids", []):
            identifiers.append(f"upi:{upi}")
        
        if not identifiers:
            # Generate session-based ID
            return f"UNKNOWN_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Hash the identifiers
        identifier_string = "|".join(sorted(identifiers))
        hash_val = hashlib.md5(identifier_string.encode()).hexdigest()[:8].upper()
        
        return f"SCMR_{hash_val}"
    
    def analyze_behavior(self, message: str) -> Dict[str, Any]:
        """
        Analyze scammer behavior from message content.
        """
        message_lower = message.lower()
        
        # Urgency analysis
        urgency_words = ["urgent", "immediately", "now", "today", "last chance", 
                        "expire", "block", "suspend", "तुरंत", "जल्दी"]
        urgency_score = sum(1 for word in urgency_words if word in message_lower)
        
        # Pressure tactics
        pressure_words = ["must", "required", "mandatory", "compulsory", "arrest",
                         "legal action", "police", "court", "fine"]
        pressure_score = sum(1 for word in pressure_words if word in message_lower)
        
        # Social engineering indicators
        social_eng_patterns = ["congratulations", "won", "selected", "lucky", 
                              "dear friend", "trust me", "believe me"]
        social_eng_score = sum(1 for p in social_eng_patterns if p in message_lower)
        
        # Technical sophistication (use of links, obfuscation)
        has_links = bool(re.search(r'https?://|bit\.ly|tinyurl|goo\.gl', message_lower))
        has_obfuscation = bool(re.search(r'[A-Za-z]\s*[A-Za-z]\s*[A-Za-z]|[0oO]', message))
        
        # Language analysis
        has_hindi = bool(re.search(r'[\u0900-\u097F]', message))
        has_english = bool(re.search(r'[a-zA-Z]{4,}', message))
        language = "hinglish" if (has_hindi and has_english) else ("hindi" if has_hindi else "english")
        
        # Overall sophistication
        sophistication = "low"
        if has_links and has_obfuscation:
            sophistication = "high"
        elif has_links or pressure_score >= 2:
            sophistication = "medium"
        
        return {
            "urgency_level": min(10, urgency_score * 2),
            "pressure_tactics": pressure_score > 0,
            "social_engineering": social_eng_score > 0,
            "uses_links": has_links,
            "uses_obfuscation": has_obfuscation,
            "language": language,
            "sophistication": sophistication,
            "threat_actor_type": self._classify_threat_actor(
                urgency_score, pressure_score, social_eng_score, has_links
            )
        }
    
    def _classify_threat_actor(
        self,
        urgency: int,
        pressure: int,
        social_eng: int,
        has_links: bool
    ) -> str:
        """Classify the type of threat actor."""
        if pressure >= 2 and has_links:
            return "organized_crime"
        elif social_eng >= 2:
            return "social_engineer"
        elif urgency >= 3:
            return "opportunistic"
        else:
            return "amateur"
    
    def create_profile(
        self,
        scammer_id: str,
        intelligence: Dict,
        behavior: Dict,
        scam_type: str
    ) -> Dict[str, Any]:
        """
        Create or update scammer profile.
        """
        if scammer_id not in self.profiles:
            self.profiles[scammer_id] = {
                "id": scammer_id,
                "first_seen": datetime.utcnow().isoformat(),
                "last_seen": datetime.utcnow().isoformat(),
                "encounter_count": 0,
                "scam_types": [],
                "known_phones": set(),
                "known_upis": set(),
                "known_accounts": set(),
                "avg_sophistication": [],
                "languages_used": set(),
                "threat_actor_type": None
            }
        
        profile = self.profiles[scammer_id]
        profile["last_seen"] = datetime.utcnow().isoformat()
        profile["encounter_count"] += 1
        
        if scam_type not in profile["scam_types"]:
            profile["scam_types"].append(scam_type)
        
        for phone in intelligence.get("phone_numbers", []):
            profile["known_phones"].add(phone)
        for upi in intelligence.get("upi_ids", []):
            profile["known_upis"].add(upi)
        for acc in intelligence.get("bank_accounts", []):
            profile["known_accounts"].add(acc)
        
        profile["languages_used"].add(behavior.get("language", "unknown"))
        profile["avg_sophistication"].append(behavior.get("sophistication", "low"))
        profile["threat_actor_type"] = behavior.get("threat_actor_type")
        
        return self.get_profile(scammer_id)
    
    def get_profile(self, scammer_id: str) -> Optional[Dict[str, Any]]:
        """Get scammer profile in serializable format."""
        if scammer_id not in self.profiles:
            return None
        
        profile = self.profiles[scammer_id]
        
        # Calculate most common sophistication
        sophistication_counts = {}
        for s in profile.get("avg_sophistication", []):
            sophistication_counts[s] = sophistication_counts.get(s, 0) + 1
        most_common_soph = max(sophistication_counts, key=sophistication_counts.get) if sophistication_counts else "unknown"
        
        return {
            "scammer_id": profile["id"],
            "first_seen": profile["first_seen"],
            "last_seen": profile["last_seen"],
            "encounter_count": profile["encounter_count"],
            "scam_types_used": profile["scam_types"],
            "known_infrastructure": {
                "phones": list(profile["known_phones"]),
                "upis": list(profile["known_upis"]),
                "bank_accounts": list(profile["known_accounts"])
            },
            "languages": list(profile["languages_used"]),
            "sophistication_level": most_common_soph,
            "threat_actor_classification": profile["threat_actor_type"],
            "risk_level": "high" if profile["encounter_count"] >= 3 else "medium"
        }
    
    def get_all_profiles(self) -> List[Dict[str, Any]]:
        """Get all scammer profiles."""
        return [self.get_profile(sid) for sid in self.profiles.keys()]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get profiling statistics."""
        return {
            "total_scammers_profiled": len(self.profiles),
            "organized_crime_actors": sum(
                1 for p in self.profiles.values() 
                if p.get("threat_actor_type") == "organized_crime"
            ),
            "repeat_offenders": sum(
                1 for p in self.profiles.values()
                if p.get("encounter_count", 0) >= 2
            )
        }


# Global profiler instance
scammer_profiler = ScammerProfiler()

__all__ = ["ScammerProfiler", "scammer_profiler"]
