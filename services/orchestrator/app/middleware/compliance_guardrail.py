from app.models.schemas import GuardrailDecision


class ComplianceGuardrail:
    FORBIDDEN_PHRASES = {
        'jail',
        'police complaint now',
        'shame',
        'public notice',
        'family will be informed',
        'blacklist forever',
        'ghar aa jaenge',
    }

    def enforce(self, text: str) -> GuardrailDecision:
        lowered = text.lower()
        for phrase in self.FORBIDDEN_PHRASES:
            if phrase in lowered:
                safe = (
                    'Main aapko respectful reminder de rahi hoon. '
                    'Agar aap chahen to main payment options ya callback slot share kar sakti hoon.'
                )
                return GuardrailDecision(allowed=False, rewritten_text=safe, reason=f'forbidden_phrase:{phrase}')

        return GuardrailDecision(allowed=True, rewritten_text=text)
