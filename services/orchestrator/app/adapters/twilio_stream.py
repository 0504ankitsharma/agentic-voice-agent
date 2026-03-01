import base64
import json
from typing import Any

from fastapi import WebSocket


class TwilioStreamAdapter:
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.stream_sid: str | None = None

    async def accept(self) -> None:
        await self.websocket.accept()

    async def recv_event(self) -> dict[str, Any]:
        raw = await self.websocket.receive_text()
        return json.loads(raw)

    async def send_audio_frame(self, pcm_mulaw_b64: str) -> None:
        payload = {
            'event': 'media',
            'streamSid': self.stream_sid,
            'media': {'payload': pcm_mulaw_b64},
        }
        await self.websocket.send_text(json.dumps(payload))

    async def clear_outbound_buffer(self) -> None:
        payload = {'event': 'clear', 'streamSid': self.stream_sid}
        await self.websocket.send_text(json.dumps(payload))

    @staticmethod
    def decode_inbound_audio(event: dict[str, Any]) -> bytes:
        payload = event.get('media', {}).get('payload', '')
        if not payload:
            return b''
        return base64.b64decode(payload)

    @staticmethod
    def encode_outbound_audio(audio_bytes: bytes) -> str:
        return base64.b64encode(audio_bytes).decode('utf-8')
