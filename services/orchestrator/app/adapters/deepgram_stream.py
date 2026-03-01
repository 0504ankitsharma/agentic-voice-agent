import asyncio
import json
from collections.abc import AsyncIterator

import websockets

from app.core.config import settings
from app.models.schemas import TranscriptEvent


class DeepgramStreamingClient:
    def __init__(self) -> None:
        self.ws = None

    async def connect(self) -> None:
        url = f'wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&model={settings.deepgram_model}&interim_results=true&language=hi'
        self.ws = await websockets.connect(
            url,
            additional_headers={'Authorization': f'Token {settings.deepgram_api_key}'},
            max_size=4 * 1024 * 1024,
        )

    async def send_audio(self, chunk: bytes) -> None:
        if self.ws is None:
            raise RuntimeError('Deepgram websocket not connected')
        await self.ws.send(chunk)

    async def transcripts(self) -> AsyncIterator[TranscriptEvent]:
        if self.ws is None:
            raise RuntimeError('Deepgram websocket not connected')

        while True:
            message = await self.ws.recv()
            parsed = json.loads(message)
            if parsed.get('type') != 'Results':
                continue
            channel = parsed.get('channel', {})
            alternatives = channel.get('alternatives', [])
            if not alternatives:
                continue
            text = alternatives[0].get('transcript', '').strip()
            if not text:
                continue
            yield TranscriptEvent(
                text=text,
                confidence=alternatives[0].get('confidence', 0.0),
                is_final=bool(parsed.get('is_final', False)),
            )

    async def close(self) -> None:
        if self.ws is not None:
            try:
                await self.ws.send(json.dumps({'type': 'CloseStream'}))
                await asyncio.wait_for(self.ws.close(), timeout=1.0)
            except Exception:
                pass
