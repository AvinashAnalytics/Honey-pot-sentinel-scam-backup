# ═══════════════════════════════════════════════════════════════════════════════
# File: app/agents/conversation_manager.py
# Description: Conversation state and phase management agent
# ═══════════════════════════════════════════════════════════════════════════════

"""Conversation Manager Agent for multi-turn engagement."""

from typing import Dict, List, Any, Optional
from app.core.memory import memory_store, ConversationMemory
from app.utils.logger import AgentLogger


class ConversationManager:
    """
    Agent for managing conversation state and phases.
    
    Handles:
    - Multi-turn conversation tracking
    - Phase progression (hook → engage → extract → stall)
    - Intelligence aggregation
    - Statistics tracking
    """
    
    # Phase definitions
    PHASES = {
        "hook": {
            "message_range": (1, 2),
            "goal": "Show initial interest, appear as easy target",
            "next": "engage"
        },
        "engage": {
            "message_range": (3, 5),
            "goal": "Build rapport, ask for proof or documents",
            "next": "extract"
        },
        "extract": {
            "message_range": (6, 8),
            "goal": "Get scammer to reveal payment details",
            "next": "stall"
        },
        "stall": {
            "message_range": (9, 50),
            "goal": "Keep conversation going with delays",
            "next": "stall"
        }
    }
    
    def __init__(self, memory: Optional[ConversationMemory] = None):
        self.memory = memory or memory_store
        self.logger = AgentLogger("conversation_manager")
    
    async def get_or_create(
        self,
        conversation_id: Optional[str] = None,
        sender_id: Optional[str] = None
    ) -> Dict:
        """
        Get existing conversation or create new one.
        
        Args:
            conversation_id: Optional existing ID
            sender_id: Optional sender identifier
            
        Returns:
            Conversation dictionary
        """
        return self.memory.get_or_create(conversation_id, sender_id)
    
    async def get(self, conversation_id: str) -> Optional[Dict]:
        """Get conversation by ID."""
        return self.memory.get(conversation_id)
    
    async def update(
        self,
        conversation_id: str,
        scammer_message: str,
        honeypot_response: str,
        intelligence: Dict,
        phase: str,
        scam_type: Optional[str] = None,
        persona: Optional[str] = None
    ) -> Dict:
        """
        Update conversation with new message exchange.
        
        Returns updated conversation.
        """
        return self.memory.update(
            conversation_id=conversation_id,
            scammer_message=scammer_message,
            honeypot_response=honeypot_response,
            intelligence=intelligence,
            phase=phase,
            scam_type=scam_type,
            persona=persona
        )
    
    def determine_phase(self, message_count: int) -> str:
        """
        Determine conversation phase based on message count.
        
        Args:
            message_count: Number of messages so far
            
        Returns:
            Phase name
        """
        if message_count <= 2:
            return "hook"
        elif message_count <= 5:
            return "engage"
        elif message_count <= 8:
            return "extract"
        else:
            return "stall"
    
    def get_phase_info(self, phase: str) -> Dict[str, Any]:
        """Get information about a phase."""
        return self.PHASES.get(phase, self.PHASES["hook"])
    
    def get_strategy(
        self,
        conversation: Dict,
        detection_result: Dict
    ) -> Dict[str, Any]:
        """
        Determine conversation strategy based on current state.
        
        Args:
            conversation: Current conversation data
            detection_result: Scam detection result
            
        Returns:
            Strategy information
        """
        message_count = len(conversation.get("history", [])) + 1
        phase = self.determine_phase(message_count)
        phase_info = self.get_phase_info(phase)
        
        # Determine trust level
        if message_count <= 2:
            trust_level = "initial"
        elif message_count <= 5:
            trust_level = "building"
        elif message_count <= 10:
            trust_level = "established"
        else:
            trust_level = "high"
        
        # Determine next goal
        intel = conversation.get("aggregated_intelligence", {})
        if phase == "extract":
            if not intel.get("upi_ids"):
                next_goal = "get_scammer_upi_id"
            elif not intel.get("bank_accounts"):
                next_goal = "get_scammer_account"
            else:
                next_goal = "keep_extracting_intel"
        else:
            next_goal = phase_info["goal"]
        
        return {
            "current_phase": phase,
            "next_goal": next_goal,
            "messages_exchanged": message_count,
            "trust_level": trust_level
        }
    
    def get_history_text(
        self,
        conversation_id: str,
        max_turns: int = 10
    ) -> str:
        """Get formatted conversation history."""
        return self.memory.get_history_text(conversation_id, max_turns)
    
    async def count_active(self) -> int:
        """Count active conversations."""
        return self.memory.count_active()
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get global statistics."""
        return self.memory.get_statistics()


__all__ = ["ConversationManager"]
