# ═══════════════════════════════════════════════════════════════════════════════
# File: app/utils/callback_client.py
# Description: Client for mandatory GUVI final result reporting
# ═══════════════════════════════════════════════════════════════════════════════

import httpx
import asyncio
from typing import Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential

from app.api.schemas import GUVIFinalCallback
from app.utils.logger import AgentLogger

logger = AgentLogger("callback_client")

GUVI_CALLBACK_URL = "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"

class GUVIMandatoryCallback:
    """
    Handles the mandatory reporting of intelligence to GUVI.
    """
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=False
    )
    async def send_final_result(self, payload: GUVIFinalCallback) -> bool:
        """
        Sends the mandatory final result payload to GUVI.
        Retries up to 5 times with exponential backoff on failure.
        """
        logger.info("Initiating mandatory result callback to GUVI", session_id=payload.sessionId)
        
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    GUVI_CALLBACK_URL,
                    json=payload.dict(),
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code in [200, 201]:
                    logger.info("GUVI callback successful", session_id=payload.sessionId)
                    return True
                else:
                    logger.error(
                        "GUVI callback failed", 
                        status=response.status_code, 
                        error=response.text,
                        session_id=payload.sessionId
                    )
                    return False
                    
        except Exception as e:
            logger.error("Network error during GUVI callback", error=str(e), session_id=payload.sessionId)
            return False

# Global instance
guvi_callback = GUVIMandatoryCallback()
