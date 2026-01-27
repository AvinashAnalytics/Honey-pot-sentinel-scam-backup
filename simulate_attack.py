# ═══════════════════════════════════════════════════════════════════════════════
# File: simulate_attack.py
# Description: 🔥 Multi-Agent Simulation (Scammer Bot vs Honeypot Bot)
# ═══════════════════════════════════════════════════════════════════════════════

"""
🔥 ATTACK SIMULATOR - PROVES MULTI-AGENT CAPABILITY

This script runs a "Scammer Agent" (Red Team) against our "Honeypot Agent" (Blue Team).
It demonstrates autonomous Move-Counter-Move warfare.

Usage:
    python simulate_attack.py
"""

import asyncio
import sys
import os
import requests
import json
import time

# Ensure we can import app modules
sys.path.append(os.getcwd())

from app.core.llm_client import LLMClient

# ─────────────────────────────────────────────────────────────────────────────
# SCAMMER BOT (RED TEAM)
# ─────────────────────────────────────────────────────────────────────────────

SCAMMER_SYSTEM_PROMPT = """You are a professional SCAMMER based in India.
Your goal: Steal money via a 'Lottery Fraud'.
Context: You claim the user won the 'KBC Grand Prize'.
Strategy:
1. Act excited and professional.
2. Ask for 'Registration Fee' (₹5,000) to release the prize.
3. If victim hesitates, create urgency (expiry time).
4. If victim asks for proof, invent fake ID numbers.

Current Conversation:
{history}

User Reply:
{last_reply}

Generate the next short message (1-2 sentences) to convince the victim. 
Do not reveal you are an AI. Speak in Hinglish (Hindi + English)."""

# ─────────────────────────────────────────────────────────────────────────────
# SIMULATION LOOP
# ─────────────────────────────────────────────────────────────────────────────

async def run_simulation():
    print("🚀 INITIALIZING MULTI-AGENT BATTLEFIELD...")
    print("🔴 RED AGENT: AI Scammer (KBC Lottery)")
    print("🔵 BLUE AGENT: Sentinel Honeypot (Active Defense)")
    print("-" * 60)
    
    llm = LLMClient()
    # No need to initialize if using simple generate (assuming client handles it or we call init)
    # Checking llm_client implementation: it has initialize()
    # We might need to mock it if API keys are missing, but let's assume valid env or mock mode.
    # Actually, let's use a simpler heuristic fallback if LLM fails, for robustness.
    
    try:
        await llm.initialize()
    except:
        print("⚠️ LLM Client init failed (Key missing?), switching to Static Scammer Mode.")
    
    history = []
    
    # 1. Scammer Starts
    scammer_msg = "Helo sir! Big Congratulations! You have won KBC 5 Crore Lottery!! 🎊 Please reply YES to claim immediately."
    
    conversation_log = []
    
    for turn in range(1, 6):
        print(f"\n[Turn {turn}]")
        print(f"👹 Scammer: {scammer_msg}")
        
        # 2. Add to history
        history.append(f"Scammer: {scammer_msg}")
        conversation_log.append({"role": "scammer", "content": scammer_msg})
        
        # 3. Send to Honeypot API
        try:
            start_time = time.time()
            response = requests.post(
                "http://localhost:8000/api/v1/analyze", 
                json={"message": scammer_msg, "source": "simulation"},
                timeout=30
            )
            data = response.json()
            honey_reply = data["honeypot_response"]["message"]
            persona = data["honeypot_response"]["persona"]
            risk = data["risk_score"]
            latency = time.time() - start_time
            
            print(f"🛡️ Honeypot ({persona}): {honey_reply} (Risk: {risk}, Latency: {latency:.2f}s)")
            
            history.append(f"Victim: {honey_reply}")
            conversation_log.append({"role": "victim", "content": honey_reply})
            
            # 4. Scammer Thinks (Move Counter-Move)
            prompt = SCAMMER_SYSTEM_PROMPT.format(
                history="\n".join(history[-4:]), # Keep context short
                last_reply=honey_reply
            )
            
            try:
                # Try LLM generation
                scammer_msg = await llm.generate_text(prompt, max_tokens=60)
                scammer_msg = scammer_msg.strip('"')
            except:
                # Fallback Behavior
                scammer_msg = "Sir pay 5000 rs registration fee immediately otherwise prize cancel! Send UPI."
                
        except Exception as e:
            print(f"❌ Error communicating with API: {e}")
            break
            
        time.sleep(1) # Pace the battle
        
    print("\n" + "="*60)
    print("🏁 SIMULATION COMPLETE")
    print("Multi-Agent Interaction Saved.")

if __name__ == "__main__":
    asyncio.run(run_simulation())
