# Product Architecture - Real-Time AI Voice Debt Collection Platform

## 1) High-Level System Design

### System Goal
A multi-tenant, real-time AI voice recovery platform for Indian NBFCs that conducts legally compliant collections conversations and maximizes:
1. Payment commitment capture (primary KPI)
2. Partial payment commitment (secondary KPI)
3. Callback scheduling with exact timestamp (tertiary KPI)

### Core Runtime Components
- **Telephony Edge**: Twilio Voice + Twilio Media Streams (`<Connect><Stream>`) for bidirectional 8kHz mu-law audio over WebSocket.
- **Streaming STT**: Deepgram live transcription with interim + final transcript events.
- **Reasoning Engine**: Gemini for policy-constrained conversational planning and response generation.
- **Streaming TTS**: ElevenLabs low-latency streaming TTS (`ulaw_8000`) for immediate playback to Twilio.
- **Orchestration API**: FastAPI WebSocket service that manages turn-taking, interruption, guardrails, and state transitions.
- **Real-Time Memory**: Redis session cache for state, interruption flags, rolling context, and replay-safe cursoring.
- **System of Record**: PostgreSQL for customer, loans, call sessions, commitments, sentiment timeline, and auditable logs.

### Logical Service Breakdown (Microservice-ready)
- `orchestrator-service` (FastAPI): WebSocket handling, state machine, call policy engine.
- `compliance-service` (internal module; separable): RBI guardrails, forbidden phrase filtering, frequency controls.
- `analytics-service` (future split): KPI aggregation, collector scorecards, model behavior telemetry.
- `scheduler-service` (future split): callback orchestration, retry windows, attempt pacing.

## 2) Low-Latency Streaming Architecture

### Latency Budget (Target: <2s turn latency)
- Audio frame arrival to transcript interim: 200-500ms
- Final transcript stabilization: 300-700ms
- Gemini reasoning first token: 250-600ms
- ElevenLabs first audio chunk: 150-400ms
- Twilio playback dispatch: 50-150ms
- **Total perceived response**: 1.0-1.9s

### Streaming Rules
- No blocking request-response design in call path.
- Inbound and outbound streams are processed on separate async tasks.
- Agent generation and TTS can be interrupted by caller speech (barge-in).
- Conversation memory updates are append-only per turn with idempotent event keys.

## 3) Data Flow Diagram (Textual)

1. Twilio hits call webhook -> TwiML instructs `<Connect><Stream url=wss://orchestrator/...>`.
2. Twilio sends WebSocket events: `start`, `media`, `stop`.
3. Orchestrator forwards `media.payload` audio chunks to Deepgram stream.
4. Deepgram emits interim/final transcripts.
5. Sentiment + intent extraction run in-stream.
6. State machine updates state based on transcript + account context.
7. Gemini receives policy prompt (state + sentiment + compliance constraints + account facts).
8. Gemini returns streaming response text.
9. Compliance middleware checks/rewrites unsafe phrasing.
10. ElevenLabs streams TTS audio chunks.
11. Orchestrator pushes audio frames to Twilio media stream.
12. If user interrupts while agent speaking -> clear Twilio outbound buffer + cancel current TTS segment.
13. Persist transcript/sentiment/events/commitments in Redis + PostgreSQL.
14. End-call: finalize outcome, store audit trail, publish analytics event.

## 4) Scaling Strategy

### Horizontal Scaling
- Stateless orchestrator pods (ECS/Fargate) behind ALB with WebSocket support.
- Sticky session at call level not required if each call is pinned to a single WebSocket connection; Redis used for shared state recovery.
- Redis cluster mode for high throughput session memory.
- PostgreSQL with read replicas for analytics-heavy queries.

### Concurrency Model
- One active async session pipeline per call.
- Backpressure controls:
  - bounded queues for transcript events
  - adaptive batching for non-critical audit writes
  - rate-limited external calls during spikes

### Multi-Tenant Isolation
- Tenant-scoped API routes + authenticated tenant identity.
- All Redis keys prefixed with tenant id.
- PostgreSQL row-level security (RLS) policies by `tenant_id`.
- Per-tenant rate limits and call attempt budgets.

## 5) Bottleneck Analysis

### Likely Bottlenecks
- Gemini token generation during peak concurrency.
- TTS first-byte latency spikes.
- PostgreSQL write amplification from per-turn logging.
- Redis hot keys for high-volume tenants.

### Mitigations
- Prompt compaction + strict token caps by state.
- Keep-alive pools + retry strategy with fallback voices.
- Async write-behind for non-critical telemetry.
- Sharded Redis keyspaces and TTL-based transcript snapshots.

## 6) Failure Handling Strategy

### Provider Failures
- Deepgram disconnect: reconnect with exponential backoff; notify caller with graceful pause line.
- Gemini timeout: fallback scripted state-specific response library.
- ElevenLabs failure: fallback voice id, then fallback static pre-recorded prompts.
- Twilio stream drop: persist partial session and mark `end_reason=transport_failure`.

### Data Layer Failures
- Redis unavailable: degrade to in-memory short-term context and increase DB writes.
- PostgreSQL temporary failure: queue writes in Redis list for later replay.

## 7) Retry Logic Design

- Use bounded exponential backoff with jitter for all outbound provider calls.
- Retry classes:
  - `transient`: network resets, 429, 5xx -> retry
  - `fatal`: 401/403 config errors -> no retry, raise ops alert
- Idempotency keys:
  - `call_session_id + turn_id + provider_request_type`

## 8) Security & Governance

- TLS everywhere.
- API secrets from AWS Secrets Manager / SSM Parameter Store.
- PII minimization in prompts (tokenized account references).
- Immutable audit logs for legal defensibility.
- Tenant-level encryption key strategy for sensitive fields.

## 9) Production Readiness Checklist

- Health checks and readiness probes
- Provider circuit breakers
- Observability (p95 latency, barge-in rate, commitment conversion)
- SLA alarms (Twilio WS drops, model timeouts)
- Disaster recovery plan (RPO/RTO with automated backups)
