# AI Voice Debt Collection Platform (NBFC)

Production-grade starter architecture for a multi-tenant, real-time AI voice debt collection system using:
- Gemini
- Twilio Media Streams
- Deepgram
- ElevenLabs
- FastAPI
- Redis
- PostgreSQL

## Quick Start

1. Copy `.env.example` to `.env` and fill values.
2. Run:
   - `docker compose up --build`
3. Verify:
   - `http://localhost:8000/health`
   - `http://localhost:8001/health`

## Key Endpoints

- `GET /health`
- `GET /metrics`
- `POST /v1/twilio/voice-webhook`
- `WS /v1/media-stream/{tenant_id}/{loan_account_id}/{customer_id}`
- `POST /v1/dialer/outbound-call`
- `POST /v1/dialer/status-callback`

## Services

- `orchestrator` (port `8000`): streaming AI orchestration and Twilio media stream handling.
- `dialer` (port `8001`): outbound call initiation via Twilio REST API.
- `scheduler` (worker): dispatches due callbacks and campaign targets to dialer.

## Required Design Docs

- `PRODUCT_ARCHITECTURE.md`
- `AI_AGENT_BEHAVIOR.md`
- `CONVERSATION_STATE_MACHINE.md`
- `TECHNICAL_STREAMING_ENGINE.md`
- `DATABASE_SCHEMA.md`
- `COMPLIANCE_AND_SAFETY.md`
- `DEPLOYMENT_GUIDE.md`
- `LOCAL_RUN_GUIDE.md`
- `NBFC_POLICY_TUNING.md`

## Twilio Signature Verification

- Twilio webhook signature validation is enabled by default in orchestrator and dialer.
- Env flags:
  - `TWILIO_VALIDATE_SIGNATURE=true|false`
  - `TWILIO_SIGNATURE_BASE_URL=https://your-public-domain`
  - `BEHAVIOR_REPETITION_SIMILARITY_THRESHOLD=0.82`
