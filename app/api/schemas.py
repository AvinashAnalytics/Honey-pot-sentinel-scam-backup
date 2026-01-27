# ═══════════════════════════════════════════════════════════════════════════════
# File: app/api/schemas.py
# Description: Pydantic models for API request/response
# ═══════════════════════════════════════════════════════════════════════════════

"""API Schemas for the Scam Honeypot System."""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any


# ─────────────────────────────────────────────────────────────────────────────
# REQUEST MODELS
# ─────────────────────────────────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """Request model for message analysis."""
    message: str = Field(..., description="The scam message to analyze", min_length=1, max_length=5000)
    conversation_id: Optional[str] = Field(None, description="Conversation ID for multi-turn tracking")
    sender_id: Optional[str] = Field(None, description="Optional sender identifier")
    auto_report: bool = Field(False, description="Auto-report to law enforcement if high risk")

class EnforcementReportRequest(BaseModel):
    """Request for manual law enforcement report."""
    conversation_id: str = Field(..., description="Conversation ID to report")
    additional_notes: Optional[str] = Field(None, description="Additional notes for report")

class UPIFreezeRequest(BaseModel):
    """Request to freeze a UPI ID."""
    upi_id: str = Field(..., description="UPI ID to freeze")
    reason: str = Field(..., description="Reason for freeze request")
    campaign_id: Optional[str] = Field(None, description="Associated campaign ID")


# ─────────────────────────────────────────────────────────────────────────────
# RESPONSE MODELS
# ─────────────────────────────────────────────────────────────────────────────

class PersonaInfo(BaseModel):
    """Persona information in response."""
    name: str
    language: str

class HoneypotResponse(BaseModel):
    """Honeypot response details."""
    message: str = Field(..., description="Generated response message")
    persona: str = Field(..., description="Persona name used")
    language: str = Field(..., description="Response language")

class ExtractedIntelligence(BaseModel):
    """Extracted intelligence from message."""
    phone_numbers: List[str] = []
    upi_ids: List[str] = []
    bank_accounts: List[str] = []
    ifsc_codes: List[str] = []
    emails: List[str] = []
    urls: List[str] = []

class ThreatIntelligence(BaseModel):
    """Threat intelligence analysis."""
    campaign_id: Optional[str] = None
    scam_pattern: Optional[str] = None
    fraud_vector: Optional[str] = None
    fraud_vector_description: Optional[str] = None
    related_entities: List[str] = []
    severity: Optional[str] = None
    iocs: Dict[str, List[str]] = {}
    ttps: List[str] = []
    recommended_actions: List[str] = []

class ConversationStrategy(BaseModel):
    """Conversation strategy information."""
    id: str
    phase: str
    phase_goal: Optional[str] = None
    message_count: int
    trust_level: Optional[str] = None
    scammer_behavior: Optional[str] = None
    adaptive_strategy: Optional[str] = None

class AnalysisDetails(BaseModel):
    """Detailed analysis information."""
    risk_indicators: List[str] = []
    matched_keywords: List[str] = []
    scam_category: str

class EnforcementAction(BaseModel):
    """Law enforcement action taken."""
    type: str
    report_id: Optional[str] = None
    request_id: Optional[str] = None
    upi_id: Optional[str] = None
    status: str

class Metadata(BaseModel):
    """Response metadata."""
    processing_time_ms: int
    timestamp: str
    version: str

class AnalyzeResponse(BaseModel):
    """Complete analysis response."""
    status: str
    is_scam: bool
    scam_type: str
    confidence: float
    threat_level: str
    risk_score: float = 0.0
    risk_explanation: List[str] = []
    explanation: Optional[List[str]] = None  # 🔥 Explainable AI
    honeypot_response: HoneypotResponse
    extracted_intelligence: ExtractedIntelligence
    aggregated_intelligence: Dict[str, List[str]] = {}
    threat_intelligence: Dict[str, Any] = {}
    campaign_cluster: Optional[str] = None  # 🔥 Campaign Clustering
    conversation: ConversationStrategy
    analysis: AnalysisDetails
    enforcement_actions: List[EnforcementAction] = []
    telemetry: Optional[Dict[str, Any]] = None
    agent_steps: Optional[List[str]] = None
    agentic_steps: Optional[List[str]] = None  # 🔥 Agentic AI Steps
    agent_loop: Optional[List[str]] = None     # 🔥 Real Agentic Loop
    adaptive_policy: Optional[Dict[str, Any]] = None
    metadata: Metadata

class ScamTypeInfo(BaseModel):
    """Scam type information."""
    description: str
    threat_level: str
    category: str
    sample_keywords: List[str]

class ScamTypesResponse(BaseModel):
    """List of scam types."""
    total_types: int
    scam_types: Dict[str, ScamTypeInfo]

class PersonaDetail(BaseModel):
    """Single persona details."""
    name: str
    age: int
    traits: List[str]
    language: str
    sample_response: str

class PersonasResponse(BaseModel):
    """List of personas."""
    total_personas: int
    personas: Dict[str, PersonaDetail]

class StatisticsResponse(BaseModel):
    """System statistics."""
    total_conversations: int
    total_messages: int
    scams_detected: int
    intelligence_extracted: int
    active_conversations: int
    scam_distribution: Dict[str, int]
    campaigns: List[Dict[str, Any]] = []
    reports_filed: int = 0

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    version: str
    llm_available: bool = False

class ConversationDetail(BaseModel):
    """Conversation details."""
    id: str
    scam_type: Optional[str]
    persona: Optional[str]
    phase: str
    message_count: int
    created_at: str
    updated_at: str
    history: List[Dict[str, Any]]
    aggregated_intelligence: Dict[str, List[str]]


# ─────────────────────────────────────────────────────────────────────────────
# GUVI CHALLENGE MANDATORY SCHEMAS
# ─────────────────────────────────────────────────────────────────────────────

class GUVIMessage(BaseModel):
    """Mandatory message format from GUVI platform."""
    sender: str = Field(..., description="scammer or user")
    text: str = Field(..., description="Message content")
    timestamp: Optional[str] = Field(None, description="ISO-8601 format")
    
    class Config:
        extra = "allow"  # Allow extra fields from platform

class GUVIInputRequest(BaseModel):
    """Mandatory input format for GUVI evaluation."""
    sessionId: str = Field(..., description="Unique session ID from platform")
    message: GUVIMessage
    conversationHistory: Optional[List[GUVIMessage]] = Field(default=[], description="Previous exchange history")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Metadata like channel/locale")
    
    class Config:
        extra = "allow"  # Allow extra fields from platform

class GUVIEngagementMetrics(BaseModel):
    """Metrics required by GUVI."""
    engagementDurationSeconds: int
    totalMessagesExchanged: int

class GUVIOutputResponse(BaseModel):
    """Mandatory response format for GUVI evaluation."""
    status: str = "success"
    scamDetected: bool
    engagementMetrics: GUVIEngagementMetrics
    extractedIntelligence: Dict[str, List[str]]
    agentNotes: str
    # 🔥 Include honeypot's response to prove agentic engagement
    honeypotResponse: Optional[str] = None

class GUVIFinalCallback(BaseModel):
    """Mandatory final report payload for GUVI evaluation endpoint."""
    sessionId: str
    scamDetected: bool
    totalMessagesExchanged: int
    extractedIntelligence: Dict[str, List[str]]
    agentNotes: str


__all__ = [
    "AnalyzeRequest",
    "AnalyzeResponse",
    "ScamTypesResponse",
    "PersonasResponse",
    "StatisticsResponse",
    "HealthResponse",
    "ConversationDetail",
    "EnforcementReportRequest",
    "UPIFreezeRequest",
    "GUVIInputRequest",
    "GUVIOutputResponse",
    "GUVIFinalCallback"
]
