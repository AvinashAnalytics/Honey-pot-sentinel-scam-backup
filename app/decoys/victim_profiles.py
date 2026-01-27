# ═══════════════════════════════════════════════════════════════════════════════
# File: app/decoys/victim_profiles.py
# Description: 🔥 Decoy Victim Profile Generator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Generates realistic fake victim profiles to bait scammers.
Provides consistent fake identities with financial data.

✅ COMPLIANCE: Operates under DPDP Act 2023 Guidelines.
- Zero Real PII Used
- Purely Synthetic Data Generation
"""

import random
from typing import Dict, Any

class VictimProfileGenerator:
    """Generates realistic decoy victim profiles."""
    
    FIRST_NAMES = ["Rajesh", "Meena", "Amit", "Sneha", "Vikram", "Suresh", "Priya", "Rahul", "Anjali"]
    LAST_NAMES = ["Sharma", "Verma", "Patel", "Gupta", "Singh", "Reddy", "Kumar", "Desai"]
    BANKS = ["SBI", "HDFC", "ICICI", "Axis Bank", "PNB", "Kotak"]
    
    def generate_profile(self) -> Dict[str, str]:
        """Generate a random victim profile with financial details."""
        first = random.choice(self.FIRST_NAMES)
        last = random.choice(self.LAST_NAMES)
        full_name = f"{first} {last}"
        bank = random.choice(self.BANKS)
        
        balance_amt = random.randint(15000, 850000)
        
        return {
            "name": full_name,
            "bank": bank,
            "balance": f"₹{balance_amt:,}",
            "upi_id": f"{first.lower()}.{last.lower()}{random.randint(1,99)}@ok{bank.lower()}",
            "account_number": str(random.randint(10000000000, 99999999999)),
            "cif_number": str(random.randint(10000000, 99999999))
        }

# Global instance
profile_generator = VictimProfileGenerator()
