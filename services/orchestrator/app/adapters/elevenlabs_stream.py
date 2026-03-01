from collections.abc import AsyncIterator

import httpx

from app.core.config import settings


class ElevenLabsStreamingClient:
    def __init__(self) -> None:
        self.base_url = 'https://api.elevenlabs.io/v1/text-to-speech'

    async def stream_tts(self, text: str, voice_id: str | None = None) -> AsyncIterator[bytes]:
        selected_voice = voice_id or settings.elevenlabs_default_voice_id
        url = f'{self.base_url}/{selected_voice}/stream?output_format=ulaw_8000'
        payload = {
            'text': text,
            'model_id': settings.elevenlabs_model_id,
            'voice_settings': {'stability': 0.35, 'similarity_boost': 0.7},
        }
        headers = {
            'xi-api-key': settings.elevenlabs_api_key,
            'accept': 'audio/mulaw',
            'content-type': 'application/json',
        }
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0)) as client:
            async with client.stream('POST', url, headers=headers, json=payload) as response:
                response.raise_for_status()
                async for chunk in response.aiter_bytes():
                    if chunk:
                        yield chunk
