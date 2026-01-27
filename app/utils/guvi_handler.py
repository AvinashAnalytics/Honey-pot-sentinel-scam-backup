# ═══════════════════════════════════════════════════════════════════════════════
# File: app/utils/guvi_handler.py
# Description: Handler to translate between GUVI payloads and internal logic
# ═══════════════════════════════════════════════════════════════════════════════

from typing import Dict, Any, List
from datetime import datetime
from app.api.schemas import GUVIInputRequest, GUVIOutputResponse, GUVIMessage
from app.agents.orchestrator import orchestrator

class GUVIHandler:
    """
    Translates GUVI-specific request formats to internal orchestrator logic.
    """
    
    @staticmethod
    async def process_guvi_message(request: GUVIInputRequest) -> GUVIOutputResponse:
        """
        Processes a GUVI-formatted message through the orchestrator.
        """
        # 1. Extract core data
        session_id = request.sessionId
        scammer_text = request.message.text
        
        # 2. Process via Orchestrator
        # We pass the GUVI sessionId as our conversation_id to maintain consistency
        result = await orchestrator.process_message(
            message=scammer_text,
            conversation_id=session_id,
            auto_report=True  # Usually desirable in hackathons
        )
        
        # 3. Calculate metrics (as required by GUVI)
        conversation = result.get("conversation", {})
        msg_count = conversation.get("message_count", 1)
        
        # Simple heuristic for engagement time (e.g., 2 mins per turn)
        duration = msg_count * 120 
        
        # 4. Filter Intelligence for GUVI format
        # GUVI requires: bankAccounts, upiIds, phishingLinks
        intel = result.get("extracted_intelligence", {})
        aggregated_intel = result.get("aggregated_intelligence", {})
        
        guvi_intel = {
            "bankAccounts": aggregated_intel.get("bank_accounts", []),
            "upiIds": aggregated_intel.get("upi_ids", []),
            "phishingLinks": aggregated_intel.get("urls", [])
        }
        
        # 5. Extract Agent Notes (Reasoning)
        # GUVI notes should be concise but professional
        explanation = result.get("explanation", ["Analysis in progress"])
        agent_notes = explanation[0] if isinstance(explanation, list) else str(explanation)
        
        # 6. Build final GUVI response
        return GUVIOutputResponse(
            status="success",
            scamDetected=result.get("is_scam", False),
            engagementMetrics={
                "engagementDurationSeconds": duration,
                "totalMessagesExchanged": msg_count
            },
            extractedIntelligence=guvi_intel,
            agentNotes=agent_notes
        )

# Global instance
guvi_handler = GUVIHandler()
