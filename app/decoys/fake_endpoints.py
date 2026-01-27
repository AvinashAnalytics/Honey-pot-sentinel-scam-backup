# ═══════════════════════════════════════════════════════════════════════════════
# File: app/decoys/fake_endpoints.py
# Description: 🔥 WINNING MODULE - Fake Banking & UPI Portals (Decoy System)
# ═══════════════════════════════════════════════════════════════════════════════

"""
🔥 FAKE DECOY ENDPOINTS
=======================
These endpoints simulate real banking and UPI portals.
The Persona Agent sends these links to scammers to "prove" payment.
When scammers click or check, they see a realistic simulation.

Features:
- Fake UPI Payment Status
- Fake KYC Verification Page
- Fake OTP Generation
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
import random
import uuid
import time
from typing import Optional

router = APIRouter(prefix="/decoys", tags=["Decoy Assets"])

# ─────────────────────────────────────────────────────────────────────────────
# 1. FAKE UPI PAYMENT PORTAL
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/upi/status", response_class=JSONResponse)
async def fake_upi_status(transaction_id: str, amount: float):
    """
    Simulates a UPI payment status check.
    Returns 'SUCCESS' to trick scammers into thinking payment is done.
    """
    # Simulate processing delay
    time.sleep(random.uniform(0.5, 1.5))
    
    return {
        "status": "SUCCESS",
        "transaction_id": transaction_id,
        "amount": f"₹{amount}",
        "recipient": "MERCHANT_VPA",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "bank_ref": f"SBI{random.randint(100000, 999999)}"
    }

# ─────────────────────────────────────────────────────────────────────────────
# 2. FAKE KYC VERIFICATION PAGE
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/bank/kyc-portal", response_class=HTMLResponse)
async def fake_kyc_portal(request: Request):
    """
    Simulates a Bank KYC portal where users 'upload' documents.
    Used to stall scammers: "Sir, I am uploading on this link."
    """
    html_content = """
    <html>
        <head>
            <title>Secure Bank KYC Portal</title>
            <style>
                body { font-family: sans-serif; text-align: center; padding: 50px; background-color: #f4f4f4; }
                .card { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); max-width: 400px; margin: auto; }
                h1 { color: #1a2980; }
                .success { color: green; font-weight: bold; }
                .loader { border: 4px solid #f3f3f3; border-top: 4px solid #3498db; border-radius: 50%; width: 30px; height: 30px; animation: spin 2s linear infinite; margin: 20px auto; }
                @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>🏦 National Bank KYC</h1>
                <p>Verifying secure connection...</p>
                <div class="loader"></div>
                <p class="success">✓ Encryption Active (256-bit)</p>
                <p>Please wait while we validate your Aadhaar credentials...</p>
            </div>
        </body>
    </html>
    """
    return html_content

# ─────────────────────────────────────────────────────────────────────────────
# 3. FAKE OTP GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/secure/otp-generate")
async def fake_otp_generator():
    """
    Generates a fake OTP to share with scammers.
    "Sir, I received this OTP: 894321"
    """
    otp = random.randint(100000, 999999)
    return {
        "otp": str(otp),
        "validity": "5 minutes",
        "message": "Do not share this OTP with anyone (Simulated)"
    }

# ─────────────────────────────────────────────────────────────────────────────
# 4. FAKE ERROR PAGE (STALLING)
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/bank/error", response_class=HTMLResponse)
async def fake_bank_error():
    """
    Simulates a Bank Server Down error.
    Used to make excuses: "Sir, link shows server down!"
    """
    return """
    <html>
        <body>
            <h1 style='color:red'>503 Service Unavailable</h1>
            <p>Bank servers are currently undergoing maintenance.</p>
            <p>Please try again after 24 hours.</p>
        </body>
    </html>
    """
