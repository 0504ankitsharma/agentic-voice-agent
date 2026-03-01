from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class SessionState(str, Enum):
    ENTRY = 'entry'
    VERIFICATION = 'verification'
    REMINDER = 'reminder'
    OBJECTION = 'objection'
    NEGOTIATION = 'negotiation'
    COMMITMENT_CAPTURE = 'commitment_capture'
    CALLBACK_SCHEDULING = 'callback_scheduling'
    ESCALATION = 'escalation'
    END_CALL = 'end_call'


class TwilioWsEvent(BaseModel):
    event: str
    streamSid: Optional[str] = None
    sequenceNumber: Optional[str] = None
    media: Optional[dict[str, Any]] = None
    start: Optional[dict[str, Any]] = None
    stop: Optional[dict[str, Any]] = None


class TranscriptEvent(BaseModel):
    text: str
    confidence: float = 0.0
    is_final: bool = False
    language: str = 'hi-IN'
    timestamp_ms: int = 0


class SentimentScore(BaseModel):
    polarity: float = Field(default=0.0, ge=-1.0, le=1.0)
    frustration: float = Field(default=0.0, ge=0.0, le=1.0)
    cooperation: float = Field(default=0.0, ge=0.0, le=1.0)
    urgency: float = Field(default=0.0, ge=0.0, le=1.0)


class PaymentCommitment(BaseModel):
    amount: float
    due_at: datetime
    payment_channel: str
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class CallbackScheduleData(BaseModel):
    scheduled_at: datetime
    timezone: str = 'Asia/Kolkata'
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class SessionContext(BaseModel):
    tenant_id: str
    account_id: str
    customer_id: str
    call_session_id: str
    stream_sid: str
    language: str = 'hi-IN'
    state: SessionState = SessionState.ENTRY
    interruption_active: bool = False
    current_agent_utterance_id: Optional[str] = None
    turns: int = 0
    sentiment: SentimentScore = Field(default_factory=SentimentScore)
    last_user_text: str = ''
    last_agent_text: str = ''
    last_agent_intent: str = 'opening'
    objection_class: str = 'none'
    hostility_turns: int = 0
    repetition_guard_count: int = 0
    callback_requested: bool = False


class GuardrailDecision(BaseModel):
    allowed: bool
    rewritten_text: str
    reason: str = ''


class AgentTurnPlan(BaseModel):
    response_text: str
    intent: str = 'reminder'
    next_state: SessionState | None = None
    ask_commitment: bool = False
    ask_callback: bool = False
    speech_rate: str = 'medium'
    pause_ms: int = 350
    compliance_tags: list[str] = Field(default_factory=list)
