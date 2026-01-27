# ═══════════════════════════════════════════════════════════════════════════════
# File: app/utils/callback_client.py
# Description: Client for mandatory GUVI final result reporting
# ═══════════════════════════════════════════════════════════════════════════════

"""
🏆 GUVI MANDATORY CALLBACK CLIENT

This module handles the automatic reporting of final intelligence results
to the GUVI evaluation endpoint. Per the hackathon requirements, this callback
is MANDATORY for scoring.

Endpoint: POST https://hackathon.guvi.in/api/updateHoneyPotFinalResult
"""

import httpx
import asyncio
from typing import Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential

from app.utils.logger import AgentLogger

logger = AgentLogger("callback_client")

GUVI_CALLBACK_URL = "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"


class GUVIMandatoryCallback:
    """
    Handles the mandatory reporting of intelligence to GUVI.
    
    Per the challenge spec, this callback is required for scoring and must be
    sent after scam detection and intelligence extraction are complete.
    """
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=False
    )
    async def send_final_result(
        self,
        session_id: str,
        scam_detected: bool,
        total_messages: int,
        extracted_intelligence: Dict[str, List[str]],
        agent_notes: str
    ) -> bool:
        """
        Sends the mandatory final result payload to GUVI.
        
        Args:
            session_id: The GUVI session ID
            scam_detected: Whether scam was detected
            total_messages: Total messages exchanged in conversation
            extracted_intelligence: Dict with bankAccounts, upiIds, etc.
            agent_notes: Summary of agent reasoning
            
        Returns:
            True if callback succeeded, False otherwise
        """
        logger.info("Initiating mandatory result callback to GUVI", session_id=session_id)
        
        # Build payload per GUVI spec
        payload = {
            "sessionId": session_id,
            "scamDetected": scam_detected,
            "totalMessagesExchanged": total_messages,
            "extractedIntelligence": extracted_intelligence,
            "agentNotes": agent_notes
        }
        
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    GUVI_CALLBACK_URL,
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code in [200, 201]:
                    logger.info("GUVI callback successful", session_id=session_id)
                    return True
                else:
                    logger.error(
                        "GUVI callback failed", 
                        status=response.status_code, 
                        error=response.text,
                        session_id=session_id
                    )
                    return False
                    
        except Exception as e:
            logger.error("Network error during GUVI callback", error=str(e), session_id=session_id)
            return False


# Global instance
guvi_callback = GUVIMandatoryCallback()
