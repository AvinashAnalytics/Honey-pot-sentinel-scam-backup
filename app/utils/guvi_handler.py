# app/utils/guvi_handler.py - GUVI API format translator

from typing import Dict, Any, List
from app.api.schemas import GUVIInputRequest, GUVIOutputResponse, GUVIEngagementMetrics
from app.agents.orchestrator import orchestrator


class GUVIHandler:
    """Translates GUVI request/response formats to internal orchestrator logic."""
    
    @staticmethod
    async def process_guvi_message(request: GUVIInputRequest) -> GUVIOutputResponse:
        """Process a GUVI-formatted message and return compliant response."""
        session_id = request.sessionId
        scammer_text = request.message.text
        
        # Inject conversation history for multi-turn context
        if request.conversationHistory:
            from app.core.memory import memory_store
            conv = memory_store.get_or_create(session_id)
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
        
        # Process via orchestrator
        result = await orchestrator.process_message(
            message=scammer_text,
            conversation_id=session_id,
            auto_report=True
        )
        
        # Calculate metrics
        conversation = result.get("conversation", {})
        msg_count = conversation.get("message_count", 1)
        history_count = len(request.conversationHistory or [])
        total_messages = msg_count + history_count
        duration = total_messages * 30  # 30 secs per turn heuristic
        
        # Build intelligence dict
        aggregated_intel = result.get("aggregated_intelligence", {})
        guvi_intel = {
            "bankAccounts": aggregated_intel.get("bank_accounts", []),
            "upiIds": aggregated_intel.get("upi_ids", []),
            "phishingLinks": aggregated_intel.get("urls", []),
            "phoneNumbers": aggregated_intel.get("phone_numbers", []),
            "suspiciousKeywords": aggregated_intel.get("keywords", [])
        }
        
        # Build agent notes
        explanation = result.get("explanation", [])
        scam_type = result.get("scam_type", "unknown")
        threat_level = result.get("threat_level", "low")
        
        if isinstance(explanation, list) and len(explanation) > 0:
            agent_notes = f"{explanation[0]} | Scam Type: {scam_type} | Threat Level: {threat_level}"
        else:
            agent_notes = f"Detected {scam_type} with {threat_level} threat level."
        
        # Get honeypot response
        honeypot_response = result.get("honeypot_response", {})
        response_msg = honeypot_response.get("message", "") if isinstance(honeypot_response, dict) else ""
        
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


guvi_handler = GUVIHandler()
