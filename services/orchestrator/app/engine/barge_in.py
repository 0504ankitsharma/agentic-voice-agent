from dataclasses import dataclass

from app.models.schemas import TranscriptEvent


@dataclass
class BargeInDecision:
    should_interrupt: bool
    reason: str


class BargeInController:
    def __init__(self, min_tokens: int = 3) -> None:
        self.min_tokens = min_tokens

    def evaluate(self, transcript: TranscriptEvent, agent_currently_speaking: bool) -> BargeInDecision:
        token_count = len(transcript.text.strip().split())
        if agent_currently_speaking and transcript.is_final and token_count >= self.min_tokens:
            return BargeInDecision(should_interrupt=True, reason='caller_interruption_detected')
        return BargeInDecision(should_interrupt=False, reason='continue')
