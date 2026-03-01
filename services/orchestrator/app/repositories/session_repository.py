import json
from datetime import datetime

from redis.asyncio import Redis
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import (
    AuditLog,
    CallbackSchedule,
    CallSession,
    PaymentCommitmentRecord,
    SentimentTracking,
)
from app.models.schemas import CallbackScheduleData, PaymentCommitment, SentimentScore, SessionContext


class SessionRepository:
    def __init__(self, db: AsyncSession, redis_client: Redis):
        self.db = db
        self.redis = redis_client

    async def create_call_session(
        self,
        call_session_id: str,
        tenant_id: str,
        loan_account_id: str,
        customer_id: str,
        twilio_call_sid: str,
    ) -> None:
        self.db.add(
            CallSession(
                id=call_session_id,
                tenant_id=tenant_id,
                loan_account_id=loan_account_id,
                customer_id=customer_id,
                twilio_call_sid=twilio_call_sid,
            )
        )
        await self.db.commit()

    async def attach_stream_sid(self, call_session_id: str, stream_sid: str) -> None:
        stmt = update(CallSession).where(CallSession.id == call_session_id).values(twilio_stream_sid=stream_sid)
        await self.db.execute(stmt)
        await self.db.commit()

    async def store_context(self, ctx: SessionContext) -> None:
        key = f'session:{ctx.tenant_id}:{ctx.call_session_id}'
        await self.redis.setex(key, 3600, ctx.model_dump_json())

    async def load_context(self, tenant_id: str, call_session_id: str) -> SessionContext | None:
        key = f'session:{tenant_id}:{call_session_id}'
        payload = await self.redis.get(key)
        if not payload:
            return None
        return SessionContext.model_validate_json(payload)

    async def save_sentiment(self, tenant_id: str, call_session_id: str, score: SentimentScore) -> None:
        self.db.add(
            SentimentTracking(
                tenant_id=tenant_id,
                call_session_id=call_session_id,
                polarity=score.polarity,
                frustration=score.frustration,
                cooperation=score.cooperation,
                urgency=score.urgency,
            )
        )
        await self.db.commit()

    async def save_commitment(self, tenant_id: str, call_session_id: str, commitment: PaymentCommitment) -> None:
        self.db.add(
            PaymentCommitmentRecord(
                tenant_id=tenant_id,
                call_session_id=call_session_id,
                promised_amount=commitment.amount,
                promised_at=commitment.due_at,
                channel=commitment.payment_channel,
                confidence=commitment.confidence,
            )
        )
        await self.db.commit()

    async def save_callback(self, tenant_id: str, call_session_id: str, callback: CallbackScheduleData) -> None:
        self.db.add(
            CallbackSchedule(
                tenant_id=tenant_id,
                call_session_id=call_session_id,
                scheduled_at=callback.scheduled_at,
                timezone=callback.timezone,
            )
        )
        await self.db.commit()

    async def append_audit(self, tenant_id: str, call_session_id: str, event_type: str, payload: dict) -> None:
        self.db.add(
            AuditLog(
                tenant_id=tenant_id,
                call_session_id=call_session_id,
                event_type=event_type,
                event_payload=payload,
            )
        )
        await self.db.commit()

    async def close_call(self, call_session_id: str, outcome_code: str, end_reason: str) -> None:
        stmt = (
            update(CallSession)
            .where(CallSession.id == call_session_id)
            .values(ended_at=datetime.utcnow(), outcome_code=outcome_code, end_reason=end_reason, status='ended')
        )
        await self.db.execute(stmt)
        await self.db.commit()

    async def push_transcript_turn(self, ctx: SessionContext, speaker: str, text: str) -> None:
        key = f'transcript:{ctx.tenant_id}:{ctx.call_session_id}'
        event = {'ts': datetime.utcnow().isoformat(), 'speaker': speaker, 'text': text}
        await self.redis.rpush(key, json.dumps(event))
        await self.redis.expire(key, 7 * 24 * 3600)
