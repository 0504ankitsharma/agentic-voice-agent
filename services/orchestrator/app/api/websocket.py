from uuid import uuid4

from fastapi import APIRouter, Depends, WebSocket
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.twilio_stream import TwilioStreamAdapter
from app.core.db import get_db_session
from app.core.redis import get_redis
from app.engine.conversation_orchestrator import ConversationOrchestrator
from app.models.schemas import SessionContext
from app.repositories.session_repository import SessionRepository

router = APIRouter(prefix='/v1', tags=['streaming'])


@router.websocket('/media-stream/{tenant_id}/{loan_account_id}/{customer_id}')
async def media_stream_ws(
    websocket: WebSocket,
    tenant_id: str,
    loan_account_id: str,
    customer_id: str,
    db: AsyncSession = Depends(get_db_session),
    redis_client: Redis = Depends(get_redis),
) -> None:
    twilio = TwilioStreamAdapter(websocket)
    await twilio.accept()

    call_session_id = str(uuid4())
    twilio_call_sid = websocket.query_params.get('call_sid', f'call_{call_session_id}')

    context = SessionContext(
        tenant_id=tenant_id,
        account_id=loan_account_id,
        customer_id=customer_id,
        call_session_id=call_session_id,
        stream_sid='pending',
    )

    repository = SessionRepository(db, redis_client)
    await repository.create_call_session(call_session_id, tenant_id, loan_account_id, customer_id, twilio_call_sid)

    orchestrator = ConversationOrchestrator(repository)
    await orchestrator.run(twilio, context)
