from app.security.twilio_signature import _compute_twilio_signature


def test_twilio_signature_is_deterministic() -> None:
    sig1 = _compute_twilio_signature(
        'https://example.com/v1/twilio/voice-webhook?tenant_id=t1',
        {'CallSid': 'CA123', 'CallStatus': 'completed'},
        'token123',
    )
    sig2 = _compute_twilio_signature(
        'https://example.com/v1/twilio/voice-webhook?tenant_id=t1',
        {'CallStatus': 'completed', 'CallSid': 'CA123'},
        'token123',
    )
    assert sig1 == sig2
