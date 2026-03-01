from app.models.schemas import SessionState


class ConversationStateMachine:
    def next_state(self, current: SessionState, user_text: str) -> SessionState:
        text = user_text.lower()

        if current == SessionState.ENTRY:
            return SessionState.VERIFICATION

        if current == SessionState.VERIFICATION:
            if any(k in text for k in ('wrong number', 'galat', 'not me')):
                return SessionState.END_CALL
            return SessionState.REMINDER

        if any(k in text for k in ('not paying', 'cannot pay', 'nahi de sakta', 'settlement')):
            return SessionState.NEGOTIATION

        if any(k in text for k in ('call later', 'baad mein', 'callback', 'later')):
            return SessionState.CALLBACK_SCHEDULING

        if any(k in text for k in ('i will pay', 'pay by', 'kar dunga', 'karte hain')):
            return SessionState.COMMITMENT_CAPTURE

        if any(k in text for k in ('abuse', 'complaint', 'lawyer', 'police')):
            return SessionState.ESCALATION

        if current == SessionState.ESCALATION:
            return SessionState.END_CALL

        if current == SessionState.COMMITMENT_CAPTURE:
            return SessionState.END_CALL

        return SessionState.OBJECTION
