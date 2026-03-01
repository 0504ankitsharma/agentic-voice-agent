from app.engine.state_machine import ConversationStateMachine
from app.models.schemas import SessionState


def test_state_machine_commitment_transition() -> None:
    machine = ConversationStateMachine()
    nxt = machine.next_state(SessionState.REMINDER, 'I will pay by tomorrow')
    assert nxt == SessionState.COMMITMENT_CAPTURE


def test_state_machine_callback_transition() -> None:
    machine = ConversationStateMachine()
    nxt = machine.next_state(SessionState.REMINDER, 'Call me later in evening')
    assert nxt == SessionState.CALLBACK_SCHEDULING


def test_state_machine_escalation_transition() -> None:
    machine = ConversationStateMachine()
    nxt = machine.next_state(SessionState.OBJECTION, 'I will complaint and call police')
    assert nxt == SessionState.ESCALATION
