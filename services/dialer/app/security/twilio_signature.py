import base64
import hashlib
import hmac
from urllib.parse import urlsplit, urlunsplit

from fastapi import HTTPException, Request, status


async def validate_twilio_signature(
    request: Request,
    auth_token: str,
    *,
    enabled: bool = True,
    signature_base_url: str = '',
) -> None:
    if not enabled:
        return

    provided = request.headers.get('X-Twilio-Signature', '')
    if not provided:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Missing Twilio signature header')

    form_data = {}
    if request.method.upper() == 'POST':
        content_type = request.headers.get('content-type', '')
        if 'application/x-www-form-urlencoded' in content_type or 'multipart/form-data' in content_type:
            form = await request.form()
            form_data = {k: str(v) for k, v in form.multi_items()}

    target_url = str(request.url)
    if signature_base_url:
        parsed_incoming = urlsplit(target_url)
        parsed_override = urlsplit(signature_base_url.rstrip('/'))
        target_url = urlunsplit(
            (
                parsed_override.scheme or parsed_incoming.scheme,
                parsed_override.netloc or parsed_incoming.netloc,
                parsed_incoming.path,
                parsed_incoming.query,
                '',
            )
        )

    expected = _compute_twilio_signature(target_url, form_data, auth_token)
    if not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Invalid Twilio signature')


def _compute_twilio_signature(url: str, params: dict[str, str], auth_token: str) -> str:
    message = url
    for key in sorted(params.keys()):
        message += key + params[key]

    digest = hmac.new(auth_token.encode('utf-8'), message.encode('utf-8'), hashlib.sha1).digest()
    return base64.b64encode(digest).decode('utf-8')
