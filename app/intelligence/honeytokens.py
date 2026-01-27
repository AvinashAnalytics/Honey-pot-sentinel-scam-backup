# ═══════════════════════════════════════════════════════════════════════════════
# File: app/intelligence/honeytokens.py
# Description: 🔥 Decoy System - Fake Credentials & Assets (Honeytokens)
# ═══════════════════════════════════════════════════════════════════════════════

"""
Honeytoken Manager - Generates fake assets to lure attackers.

Features:
- Fake Bank Credentials (that trigger alerts when used)
- Fake UPI IDs (decoy)
- Fake Identity Documents (PAN, Aadhaar)
- Fake System Login Portals
"""

import random
from typing import Dict, Any, List
import hashlib
from datetime import datetime

class HoneytokenManager:
    """
    Manages generation and tracking of Honeytokens.
    """
    
    def __init__(self):
        self.active_tokens = {}
        
    def generate_fake_bank_credentials(self, bank_name: str = "HDFC") -> Dict[str, str]:
        """Generate a fake bank login that looks real."""
        username = f"user_{random.randint(1000,9999)}"
        password = f"Pass@{random.randint(100,999)}"
        token_id = hashlib.md5(f"{username}{password}".encode()).hexdigest()[:8]
        
        token = {
            "type": "bank_credential",
            "bank": bank_name,
            "username": username,
            "password": password,
            "login_url": f"https://netbanking-{bank_name.lower()}-secure.com/login",
            "token_id": token_id,
            "created_at": datetime.utcnow().isoformat()
        }
        self.active_tokens[token_id] = token
        return token

    def generate_fake_upi(self) -> str:
        """Generate a decoy UPI ID."""
        handles = ["okaxis", "okhdfcbank", "paytm", "ybl"]
        names = ["payment", "merchant", "secure", "shop"]
        return f"{random.choice(names)}_{random.randint(100,999)}@{random.choice(handles)}"

    def get_decoy_system_portal(self) -> Dict[str, Any]:
        """
        Returns details of a deployed Decoy Portal (Fake Asset).
        """
        return {
            "portal_name": "Secure Payment Gateway V2",
            "url": "http://192.168.1.105:8080/admin",
            "vulnerability": "Weak Password",
            "honeypot_type": "Low-Interaction Web Trap"
        }

# Global instance
honeytoken_manager = HoneytokenManager()
