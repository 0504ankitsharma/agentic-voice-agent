from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from app.core.config import settings
from app.security.twilio_signature import validate_twilio_signature

router = APIRouter(prefix='/v1/twilio', tags=['twilio'])


@router.post('/voice-webhook')
async def voice_webhook(request: Request) -> Response:
    await validate_twilio_signature(
        request,
        settings.twilio_auth_token,
        enabled=settings.twilio_validate_signature,
        signature_base_url=settings.twilio_signature_base_url,
    )

    tenant_id = request.query_params.get('tenant_id', '').strip()
    loan_account_id = request.query_params.get('loan_account_id', '').strip()
    customer_id = request.query_params.get('customer_id', '').strip()

    form = await request.form()
    call_sid = str(form.get('CallSid', 'unknown'))

    if not tenant_id or not loan_account_id or not customer_id:
        raise HTTPException(status_code=422, detail='Missing tenant/account/customer in query params')

    if not settings.twilio_webhook_base_url:
        raise HTTPException(status_code=500, detail='TWILIO_WEBHOOK_BASE_URL is not configured')

    stream_base = settings.twilio_webhook_base_url.rstrip('/').replace('https://', 'wss://').replace('http://', 'ws://')
    ws_url = f'{stream_base}/v1/media-stream/{tenant_id}/{loan_account_id}/{customer_id}?call_sid={call_sid}'

    twiml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Response>'
        '<Connect>'
        f'<Stream url="{ws_url}" />'
        '</Connect>'
        '</Response>'
    )
    return Response(content=twiml, media_type='application/xml')
