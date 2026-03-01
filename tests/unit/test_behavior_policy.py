from app.engine.behavior_policy import BehaviorPolicy
from app.models.schemas import SentimentScore, SessionContext, SessionState


def test_behavior_policy_objection_classifier() -> None:
    policy = BehaviorPolicy()
    assert policy.classify_objection('Abhi paise nahi hain') == 'cannot_pay'
    assert policy.classify_objection('Please call later in evening') == 'call_later'


def test_behavior_policy_non_repetition_rewrites() -> None:
    policy = BehaviorPolicy(0.7)
    context = SessionContext(
        tenant_id='t1',
        account_id='a1',
        customer_id='c1',
        call_session_id='s1',
        stream_sid='st1',
        state=SessionState.NEGOTIATION,
    )
    context.objection_class = 'cannot_pay'
    context.last_agent_text = 'Kya aap aaj payment kar sakte hain?'

    rewritten = policy.enforce_non_repetition(context, 'Kya aap aaj payment kar sakte hain?')
    assert rewritten != context.last_agent_text
    assert 'partial' in rewritten.lower()


def test_behavior_policy_tone_for_hostility() -> None:
    policy = BehaviorPolicy()
    tone = policy.tone_from_sentiment(
        SentimentScore(polarity=-0.5, frustration=0.8, cooperation=0.1, urgency=0.4),
        'hostile',
        hostility_turns=2,
    )
    assert tone.speech_rate == 'slow'
    assert tone.negotiation_style == 'de-escalation'
