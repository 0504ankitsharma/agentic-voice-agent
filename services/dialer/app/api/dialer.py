import json

from fastapi import APIRouter, HTTPException, Request

from app.core.config import settings
from app.models.schemas import OutboundCallRequest, OutboundCallResponse
from app.security.twilio_signature import validate_twilio_signature
from app.services.repository import DialerRepository
from app.services.twilio_dialer import TwilioDialerClient

router = APIRouter(prefix='/v1/dialer', tags=['dialer'])


@router.post('/outbound-call', response_model=OutboundCallResponse)
async def outbound_call(payload: OutboundCallRequest) -> OutboundCallResponse:
    repo = DialerRepository()
    client = TwilioDialerClient()

    await repo.enqueue_call_attempt(
        tenant_id=payload.tenant_id,
        loan_account_id=payload.loan_account_id,
        customer_id=payload.customer_id,
        to_phone=payload.customer_phone_e164,
    )

    call_sid = await client.create_outbound_call(
        to_phone=payload.customer_phone_e164,
        tenant_id=payload.tenant_id,
        loan_account_id=payload.loan_account_id,
        customer_id=payload.customer_id,
    )
    await repo.set_call_sid(payload.tenant_id, payload.customer_id, call_sid)

    return OutboundCallResponse(status='initiated', call_sid=call_sid)


@router.post('/status-callback')
async def status_callback(request: Request) -> dict[str, str]:
    await validate_twilio_signature(
        request,
        settings.twilio_auth_token,
        enabled=settings.twilio_validate_signature,
        signature_base_url=settings.twilio_signature_base_url,
    )

    form = await request.form()
    call_sid = str(form.get('CallSid', ''))
    call_status = str(form.get('CallStatus', ''))
    call_duration = str(form.get('CallDuration', '0'))

    if not call_sid or not call_status:
        raise HTTPException(status_code=422, detail='Missing CallSid or CallStatus')

    repo = DialerRepository()
    try:
        raw_payload = json.dumps({'CallStatus': call_status, 'CallDuration': call_duration})
        await repo.update_status(call_sid, call_status, raw_payload)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f'failed to persist status: {exc}') from exc

    return {'status': 'ok'}
