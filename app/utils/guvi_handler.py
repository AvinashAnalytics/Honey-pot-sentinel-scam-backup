# ═══════════════════════════════════════════════════════════════════════════════
# File: app/utils/guvi_handler.py
# Description: Handler to translate between GUVI payloads and internal logic
# ═══════════════════════════════════════════════════════════════════════════════

"""
🏆 GUVI HACKATHON COMPLIANCE MODULE

This handler is the bridge between GUVI's session-based API format and our
internal Multi-Agent Orchestrator. It ensures:
 1. Correct schema translation
 2. Multi-turn conversation tracking
 3. Proper intelligence extraction formatting
 4. Automatic final result callback
"""

from typing import Dict, Any, List
from datetime import datetime
from app.api.schemas import GUVIInputRequest, GUVIOutputResponse, GUVIEngagementMetrics
from app.agents.orchestrator import orchestrator


class GUVIHandler:
    """
    Translates GUVI-specific request formats to internal orchestrator logic.
    """
    
    @staticmethod
    async def process_guvi_message(request: GUVIInputRequest) -> GUVIOutputResponse:
        """
        Processes a GUVI-formatted message through our orchestrator.
        
        Flow:
        1. Extract sessionId and message text
        2. Pass conversationHistory for multi-turn context
        3. Route through Multi-Agent Orchestrator
        4. Transform result to GUVI-compliant output
        """
        # 1. Extract core data
        session_id = request.sessionId
        scammer_text = request.message.text
        
        # 🔥 MAJOR FIX: Inject GUVI history into our memory for multi-turn context
        # This ensures the AI can adapt based on previous conversation turns
        if request.conversationHistory:
            from app.core.memory import memory_store
            conv = memory_store.get_or_create(session_id)
            # Populate history from GUVI if our memory is empty for this session
            if len(conv.get("history", [])) == 0:
                for msg in request.conversationHistory:
                    is_scammer = msg.sender == "scammer"
                    conv["history"].append({
                        "turn": len(conv["history"]) + 1,
                        "scammer_message": msg.text if is_scammer else "",
                        "honeypot_response": msg.text if not is_scammer else "",
                        "timestamp": msg.timestamp or "",
                        "phase": "hook"
                    })
                conv["message_count"] = len(conv["history"])
        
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
        
        # Include conversation history count
        history_count = len(request.conversationHistory or [])
        total_messages = msg_count + history_count
        
        # Simple heuristic for engagement time (e.g., 30 secs per turn)
        duration = total_messages * 30
        
        # 4. Filter Intelligence for GUVI format
        # GUVI requires: bankAccounts, upiIds, phishingLinks, phoneNumbers, suspiciousKeywords
        aggregated_intel = result.get("aggregated_intelligence", {})
        
        guvi_intel = {
            "bankAccounts": aggregated_intel.get("bank_accounts", []),
            "upiIds": aggregated_intel.get("upi_ids", []),
            "phishingLinks": aggregated_intel.get("urls", []),
            "phoneNumbers": aggregated_intel.get("phone_numbers", []),
            "suspiciousKeywords": aggregated_intel.get("keywords", [])
        }
        
        # 5. Extract Agent Notes (Reasoning)
        # Use explanation from risk scorer if available
        explanation = result.get("explanation", [])
        scam_type = result.get("scam_type", "unknown")
        threat_level = result.get("threat_level", "low")
        
        if isinstance(explanation, list) and len(explanation) > 0:
            agent_notes = f"{explanation[0]} | Scam Type: {scam_type} | Threat Level: {threat_level}"
        else:
            agent_notes = f"Detected {scam_type} with {threat_level} threat level."
        
        # 6. Get the honeypot's response to prove agentic engagement
        honeypot_response = result.get("honeypot_response", {})
        response_msg = honeypot_response.get("message", "") if isinstance(honeypot_response, dict) else ""
        
        # 7. Build final GUVI response
        return GUVIOutputResponse(
            status="success",
            scamDetected=result.get("is_scam", False),
            engagementMetrics=GUVIEngagementMetrics(
                engagementDurationSeconds=duration,
                totalMessagesExchanged=total_messages
            ),
            extractedIntelligence=guvi_intel,
            agentNotes=agent_notes,
            honeypotResponse=response_msg
        )


# Global instance
guvi_handler = GUVIHandler()
