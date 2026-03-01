from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

from app.models.schemas import SentimentScore, SessionContext, SessionState


@dataclass
class ToneProfile:
    speech_rate: str
    empathy_level: str
    negotiation_style: str
    max_words: int


class BehaviorPolicy:
    OBJECTION_PATTERNS: dict[str, tuple[str, ...]] = {
        'cannot_pay': ('paise nahi', 'nahi de sakta', 'cannot pay', 'no money', 'salary nahi'),
        'already_paid': ('already paid', 'kar diya', 'payment done', 'paid already'),
        'call_later': ('call later', 'baad mein', 'later', 'busy', 'abhi nahi'),
        'wrong_party': ('wrong number', 'galat number', 'not me', 'main nahi'),
        'dispute': ('dispute', 'galat charge', 'wrong charge', 'interest zyada'),
        'hostile': ('harass', 'complaint', 'stop calling', 'bakwas', 'nonsense', 'lawyer'),
    }

    def classify_objection(self, text: str) -> str:
        lowered = text.lower()
        for label, patterns in self.OBJECTION_PATTERNS.items():
            if any(token in lowered for token in patterns):
                return label
        return 'none'

    def system_prompt(self, context: SessionContext) -> str:
        tone = self.tone_from_sentiment(context.sentiment, context.objection_class, context.hostility_turns)
        return (
            'You are Aarohi, an Indian NBFC voice recovery specialist. '
            'Be humane, non-threatening, and legally safe. '
            'Never shame, insult, or pressure with fear. '
            'Speak concise Hindi/Hinglish. '
            f'Current state={context.state.value}; objection_class={context.objection_class}; '
            f'tone_rate={tone.speech_rate}; empathy={tone.empathy_level}; style={tone.negotiation_style}. '
            'Output must be valid JSON only. '
            'Primary KPI: payment commitment with amount and date. '
            'Secondary KPI: partial payment today. '
            'Tertiary KPI: exact callback slot.'
        )

    def response_constraints(self, state: SessionState, objection_class: str) -> str:
        base = (
            'Rules: 1) 1-2 short sentences. 2) Ask one actionable question only. '
            '3) Use respectful aap-form. 4) No legal threats. 5) No repetition of prior sentence.'
        )

        if state == SessionState.VERIFICATION:
            return f'{base} Verify identity with minimal PII. If mismatch, close politely.'
        if state == SessionState.REMINDER:
            return f'{base} Remind due amount briefly and offer two options: pay now or callback.'
        if state == SessionState.OBJECTION:
            return f'{base} Acknowledge objection={objection_class} and provide one matching resolution option.'
        if state == SessionState.NEGOTIATION:
            return (
                f'{base} Offer structured choice: full today, partial today + date, or callback. '
                'Push for concrete amount and timestamp.'
            )
        if state == SessionState.COMMITMENT_CAPTURE:
            return f'{base} Confirm amount, date/time IST, payment channel, and explicit yes.'
        if state == SessionState.CALLBACK_SCHEDULING:
            return f'{base} Capture exact callback time in IST. Avoid generic "later".'
        if state == SessionState.ESCALATION:
            return f'{base} De-escalate, apologize once, and offer supervisor callback slot.'
        return f'{base} Stay calm and close loop with clear next step.'

    def tone_from_sentiment(self, sentiment: SentimentScore, objection_class: str, hostility_turns: int) -> ToneProfile:
        if objection_class == 'hostile' or hostility_turns >= 2 or sentiment.frustration >= 0.7:
            return ToneProfile('slow', 'high', 'de-escalation', 18)
        if sentiment.cooperation >= 0.7:
            return ToneProfile('medium-fast', 'medium', 'direct_close', 20)
        if objection_class in {'cannot_pay', 'dispute'}:
            return ToneProfile('medium-slow', 'high', 'problem_solving', 22)
        return ToneProfile('medium', 'medium', 'option_framing', 20)

    def enforce_non_repetition(self, context: SessionContext, candidate_text: str) -> str:
        previous = (context.last_agent_text or '').strip().lower()
        current = (candidate_text or '').strip()
        if not previous or not current:
            return candidate_text

        similarity = SequenceMatcher(None, previous, current.lower()).ratio()
        if similarity < self.repetition_similarity_threshold:
            return candidate_text

        context.repetition_guard_count += 1
        prefix = 'Samajh gayi. '
        if context.objection_class == 'cannot_pay':
            return f'{prefix}Kya aap aaj ek chhota partial amount confirm kar sakte hain?'
        if context.objection_class == 'call_later':
            return f'{prefix}Aap 4 baje ya 6 baje callback prefer karenge?'
        if context.objection_class == 'already_paid':
            return f'{prefix}Kripya payment reference share kar dein, main verify karwa deti hoon.'
        return f'{prefix}Main aapko easy option dena chahti hoon, aap pay-now ya callback mein kya choose karenge?'
    def __init__(self, repetition_similarity_threshold: float = 0.82) -> None:
        self.repetition_similarity_threshold = repetition_similarity_threshold
