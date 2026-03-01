# Local Run Guide (No Docker, Free-Tier APIs)

This guide runs the platform directly on your machine using Python processes and free-tier/trial API plans.

## 1) What You Need

- Python 3.12+
- PostgreSQL (local install) OR free hosted Postgres
- Redis (local install) OR free hosted Redis
- Public HTTPS tunnel for Twilio webhooks (for local machine), e.g. `ngrok`

## 2) Free-Tier API Setup

### Gemini (Google AI Studio)
- Create API key in Google AI Studio.
- Put it in `GEMINI_API_KEY`.

### Twilio (Trial)
- Create Twilio trial account.
- Get:
  - `TWILIO_ACCOUNT_SID`
  - `TWILIO_AUTH_TOKEN`
  - `TWILIO_PHONE_NUMBER` (trial number)
- Verify destination phone numbers in Twilio trial console.

### Deepgram
- Create Deepgram account and API key.
- Use free credits/trial key in `DEEPGRAM_API_KEY`.
- Set `DEEPGRAM_MODEL` (default in repo: `nova-2-phonecall`).

### ElevenLabs
- Create ElevenLabs account and API key.
- Use free-tier key in `ELEVENLABS_API_KEY`.
- Set `ELEVENLABS_MODEL_ID` and `ELEVENLABS_DEFAULT_VOICE_ID` from your account.

## 3) Local Infra (No Docker)

### Option A: Local installs
- Install PostgreSQL and create DB: `voice_agent`
- Install Redis and run it on `localhost:6379`

### Option B: Free hosted
- Postgres: use free hosted DB and set `POSTGRES_DSN` + `POSTGRES_DSN_SYNC`
- Redis: use free hosted Redis and set `REDIS_URL`

## 4) Environment File

1. Copy `.env.example` -> `.env`
2. Fill all API keys and URLs.

Important for local tunnel + Twilio signature:
- `TWILIO_WEBHOOK_BASE_URL=https://<your-public-domain>`
- `TWILIO_SIGNATURE_BASE_URL=https://<your-public-domain>`
- keep `TWILIO_VALIDATE_SIGNATURE=true`

If debugging locally without Twilio callback signing, temporarily set:
- `TWILIO_VALIDATE_SIGNATURE=false`

## 5) Install Python Dependencies

From repo root:

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

pip install -r services/orchestrator/requirements.txt
pip install -r services/dialer/requirements.txt
pip install -r services/scheduler/requirements.txt
pip install -r requirements-dev.txt
```

## 6) Run DB Migrations

Apply SQL files in order:
- `services/orchestrator/migrations/001_init.sql`
- `services/orchestrator/migrations/002_campaigns_and_call_attempts.sql`

Use any SQL client or psql.

## 7) Start Services (3 Terminals)

### Terminal 1: Orchestrator
```bash
cd services/orchestrator
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Terminal 2: Dialer
```bash
cd services/dialer
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### Terminal 3: Scheduler Worker
```bash
cd services/scheduler
python -m app.main
```

## 8) Expose Public URL for Twilio

Run ngrok (example):

```bash
ngrok http 8000
```

Then update `.env`:
- `TWILIO_WEBHOOK_BASE_URL=https://<ngrok-domain>`
- `TWILIO_SIGNATURE_BASE_URL=https://<ngrok-domain>`

Restart orchestrator and dialer after changing `.env`.

## 9) Twilio Console Setup

- Voice webhook for your Twilio number should point to dialer-triggered flow (outbound call path is preferred).
- For outbound initiated calls, dialer sends Twilio to:
  - `POST https://<public-domain>/v1/twilio/voice-webhook?...`

## 10) Quick Smoke Test

1. Health checks:
- `GET http://localhost:8000/health`
- `GET http://localhost:8001/health`

2. Trigger outbound call:

```bash
curl -X POST http://localhost:8001/v1/dialer/outbound-call \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id":"default",
    "loan_account_id":"11111111-1111-1111-1111-111111111111",
    "customer_id":"22222222-2222-2222-2222-222222222222",
    "customer_phone_e164":"+91XXXXXXXXXX"
  }'
```

3. Observe logs in all services for:
- Twilio status callback accepted (signature verified)
- Media stream start
- Transcript events
- Agent response audio frames

## 11) Notes for Free-Tier Limits

- Twilio trial requires verified destination numbers.
- Free tiers may have lower rate limits and slower responses.
- Keep concurrency low (`1-3` calls) during local testing.
- For stable low-latency demos, prefer wired internet and close background apps.
