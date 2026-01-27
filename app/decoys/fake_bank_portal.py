"""
🔥 Fake Bank Portal Decoy.
Simulates a vulnerable banking interface to trap scammers.
"""
import random

class FakeBankPortal:
    def get_login_page(self):
        return {
            "html": "<html>...Fake HDFC Login...</html>",
            "vulnerability": "SQL Injection in username field",
            "honeytoken_params": ["username", "otp"]
        }
