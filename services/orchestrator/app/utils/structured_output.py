import json
import re
from typing import Any


class StructuredOutputParser:
    JSON_BLOCK = re.compile(r'\{.*\}', re.DOTALL)

    @classmethod
    def parse(cls, raw_text: str) -> dict[str, Any] | None:
        if not raw_text.strip():
            return None

        cleaned = raw_text.strip()
        if cleaned.startswith('```'):
            cleaned = cleaned.replace('```json', '').replace('```', '').strip()

        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        match = cls.JSON_BLOCK.search(cleaned)
        if not match:
            return None

        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            return None

        return None
