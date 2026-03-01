import json
from collections.abc import AsyncIterator

import httpx

from app.core.config import settings
from app.models.schemas import AgentTurnPlan
from app.utils.structured_output import StructuredOutputParser


class GeminiClient:
    def __init__(self) -> None:
        self.base_url = 'https://generativelanguage.googleapis.com/v1beta/models'
        self.model = 'gemini-2.0-flash'

    async def generate_response(self, system_prompt: str, user_text: str) -> str:
        url = f'{self.base_url}/{self.model}:generateContent?key={settings.gemini_api_key}'
        payload = {
            'system_instruction': {'parts': [{'text': system_prompt}]},
            'contents': [{'role': 'user', 'parts': [{'text': user_text}]}],
            'generationConfig': {
                'temperature': 0.3,
                'maxOutputTokens': 256,
                'topK': 40,
                'topP': 0.95,
            },
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            parsed = response.json()
            try:
                text = (
                    parsed.get('candidates', [{}])[0]
                    .get('content', {})
                    .get('parts', [{}])[0]
                    .get('text', '')
                    .strip()
                )
                return text
            except Exception:
                return ''

    async def generate_structured_turn(self, system_prompt: str, user_text: str) -> AgentTurnPlan:
        json_schema_hint = (
            'Return valid JSON only with keys: '
            'response_text (string), intent (string), next_state (string|null), '
            'ask_commitment (boolean), ask_callback (boolean), '
            'speech_rate (string), pause_ms (number), compliance_tags (array of strings).'
        )
        prompt = f'{user_text}\n\n{json_schema_hint}'

        merged = await self.generate_response(system_prompt, prompt)
        parsed = StructuredOutputParser.parse(merged)
        if not parsed:
            return AgentTurnPlan(response_text=merged[:280] or 'Main aapki baat samajh rahi hoon.', intent='fallback')

        try:
            return AgentTurnPlan.model_validate(parsed)
        except Exception:
            return AgentTurnPlan(
                response_text=str(parsed.get('response_text', 'Main aapki baat samajh rahi hoon.'))[:280],
                intent=str(parsed.get('intent', 'fallback')),
            )
