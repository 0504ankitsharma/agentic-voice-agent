# Technical Streaming Engine

## 1) Twilio Media Stream Handling

### Inbound Events
- `start`: capture `streamSid`, initialize session memory
- `media`: decode base64 mu-law payload and push to Deepgram socket
- `stop`: finalize and persist call outcome

### Outbound Events
- `media`: send base64 mu-law chunks from ElevenLabs stream
- `clear`: force stop buffered audio when barge-in detected

## 2) WebSocket Concurrency Handling

- Each call session has dedicated async tasks:
  - Twilio inbound reader
  - Deepgram transcript consumer
  - Gemini planner/generator
  - ElevenLabs stream sender
- Outbound audio protected by lock to prevent frame interleaving.
- Cancellation tokens propagate on stop/disconnect.

## 3) Deepgram Streaming Integration

- Endpoint: `wss://api.deepgram.com/v1/listen`
- Settings:
  - encoding: `mulaw`
  - sample_rate: `8000`
  - model: env `DEEPGRAM_MODEL`
  - interim_results: `true`
- Use interim transcripts for interruption sensing.
- Use final transcripts for state transitions and persistence.

## 4) Gemini Streaming Response Handling

- Send compact prompt with:
  - state
  - customer latest utterance
  - compliance constraints
  - sentiment/tone directive
- Receive stream chunks and build response incrementally.
- Apply max token cap for latency stability.

## 5) ElevenLabs Low-Latency TTS Streaming

- Endpoint: `/v1/text-to-speech/{voice_id}/stream`
- Output format: `ulaw_8000` (Twilio compatible)
- Chunk-forward directly to Twilio; no full-buffer wait.
- Voice speed adaptation based on sentiment profile.

## 6) Barge-In Stop-Audio Mechanism

### Trigger
- final transcript with sufficient lexical confidence while agent speaking

### Action Sequence
1. set `interruption_active=true`
2. send Twilio `clear` event
3. cancel current TTS stream task
4. acknowledge caller utterance
5. generate new response from latest state

## 7) Redis Real-Time Memory Structure

### Key Design
- `session:{tenant}:{call_session_id}` -> serialized session context
- `transcript:{tenant}:{call_session_id}` -> append-only turns list (TTL)
- `interrupt:{tenant}:{call_session_id}` -> transient interruption state
- `retry:{tenant}:{call_session_id}` -> provider retry counters

### TTL Policy
- active session: 1 hour
- transcript list: 7 days (or policy-dependent)
- retry counters: 15 minutes

## 8) Session Object Schema (Operational)

- `tenant_id`
- `call_session_id`
- `customer_id`
- `loan_account_id`
- `state`
- `turn_count`
- `last_user_text`
- `sentiment {polarity, frustration, cooperation, urgency}`
- `interruption_active`
- `current_agent_utterance_id`
- `callback_requested`

## 9) Performance Tuning Rules

- Keep prompt under strict token budget; include only last 2-3 critical turns.
- Use connection pools for HTTP/WebSocket clients.
- Coalesce non-critical writes to DB on turn boundaries.
- Apply p95 latency alarms per provider.
- Maintain per-tenant concurrency quotas.

## 10) Expected Latency Targets

- STT interim: <=500ms
- STT final: <=900ms
- LLM first token: <=600ms
- TTS first audio byte: <=400ms
- End-to-end first response audio after customer stop: <=2s

## 11) Reliability Controls

- Circuit breaker per provider dependency
- Fail-open safe scripts for temporary model outages
- Graceful downgrade: AI response -> deterministic policy templates
- Persist every state transition in audit logs
