import logging
from urllib.parse import urlencode

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class TwilioDialerClient:
    def __init__(self) -> None:
        self.base_url = f'https://api.twilio.com/2010-04-01/Accounts/{settings.twilio_account_sid}'

    async def create_outbound_call(
        self,
        to_phone: str,
        tenant_id: str,
        loan_account_id: str,
        customer_id: str,
    ) -> str:
        callback_query = urlencode(
            {
                'tenant_id': tenant_id,
                'loan_account_id': loan_account_id,
                'customer_id': customer_id,
            }
        )
        public_base = settings.twilio_webhook_base_url.rstrip('/') if settings.twilio_webhook_base_url else settings.orchestrator_base_url.rstrip('/')
        dialer_base = settings.dialer_public_base_url.rstrip('/') if settings.dialer_public_base_url else public_base

        voice_webhook = f'{public_base}/v1/twilio/voice-webhook'
        status_callback = f'{dialer_base}/v1/dialer/status-callback'

        form = {
            'To': to_phone,
            'From': settings.twilio_phone_number,
            'Url': f'{voice_webhook}?{callback_query}',
            'Method': 'POST',
            'StatusCallback': status_callback,
            'StatusCallbackMethod': 'POST',
            'StatusCallbackEvent': 'initiated ringing answered completed',
        }

        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                f'{self.base_url}/Calls.json',
                data=form,
                auth=(settings.twilio_account_sid, settings.twilio_auth_token),
            )
            response.raise_for_status()
            payload = response.json()
            return payload['sid']
