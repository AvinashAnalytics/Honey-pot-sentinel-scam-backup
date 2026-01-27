"""
🔥 Fake UPI Service.
Simulates a payment gateway to capture scammer VPA details.
"""
import random

class FakeUPIService:
    def generate_payment_link(self, amount: float):
        ref_id = f"pay_{random.randint(100000, 999999)}"
        return {
            "link": f"https://npci-secure-gateway.com/pay?ref={ref_id}&amt={amount}",
            "tracking_id": ref_id,
            "honeytoken_upi": "decoy123@ybl"
        }
