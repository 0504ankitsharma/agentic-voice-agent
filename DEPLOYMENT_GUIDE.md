# Deployment Guide (AWS ECS Recommended)

## 1) Environment Setup

### Required Secrets
- GEMINI_API_KEY
- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN
- TWILIO_PHONE_NUMBER
- TWILIO_WEBHOOK_BASE_URL
- ELEVENLABS_API_KEY
- ELEVENLABS_MODEL_ID
- ELEVENLABS_DEFAULT_VOICE_ID
- DEEPGRAM_API_KEY
- DEEPGRAM_MODEL
- POSTGRES_DSN
- REDIS_URL

Store in **AWS Secrets Manager** and inject into ECS task runtime.

## 2) Docker Steps

1. Build image:
   `docker build -t voice-orchestrator:latest ./services/orchestrator`
2. Run locally with dependencies:
   `docker compose up --build`
3. Health check:
   `GET /health`

## 3) Production Configuration

- ECS launch type: Fargate
- Task CPU/Memory baseline: 1 vCPU / 2 GB per 40-60 concurrent calls
- Autoscaling metric: active websocket sessions + CPU + p95 latency
- Use ALB with HTTP/1.1 WebSocket upgrade support
- Deploy as 3 ECS services:
  - `orchestrator` (WebSocket + AI)
  - `dialer` (Twilio REST outbound)
  - `scheduler` (campaign/callback worker)

## 4) Load Balancing

- ALB target group with deregistration delay tuned for active calls.
- Route by host/path if multi-service split is introduced.
- Use health check endpoint `/health` and readiness checks.

## 5) Horizontal Scaling

- Scale orchestrator tasks by concurrent call count.
- Keep app stateless; all shared session context in Redis.
- Use Redis cluster and Multi-AZ PostgreSQL for HA.

## 6) Monitoring Stack (Prometheus + Grafana)

Track:
- active calls
- turn latency (STT, LLM, TTS, end-to-end)
- barge-in rate
- commitment conversion
- error rates by provider and tenant

Dashboards:
- Real-time operations dashboard
- Compliance/guardrail dashboard
- KPI conversion dashboard

## 7) Log Aggregation

- JSON structured logs from FastAPI
- Ship logs via FireLens/Fluent Bit to CloudWatch or OpenSearch
- Include correlation ids: `tenant_id`, `call_session_id`, `twilio_call_sid`

## 8) Security Hardening

- Private subnets for ECS tasks
- Security groups with strict egress rules
- TLS termination on ALB, optional mTLS internally
- WAF rules for API endpoints
- Dependabot/SCA scan in CI pipeline

## 9) Secrets Management Best Practices

- never bake API keys into images
- rotate keys quarterly or on incident
- separate secrets per environment and tenant tier if required
- least-privilege IAM roles for task execution and secrets read

## 10) Release Strategy

- Blue/green deployment on ECS (CodeDeploy)
- Canary tenant rollout for new model/prompt packs
- Automatic rollback on latency/error SLO breach

## 12) CI/CD (GitHub Actions)

- Workflow file: `.github/workflows/ci-cd.yml`
- PR pipeline:
  - Ruff lint
  - Pytest unit tests
- Main branch pipeline:
  - Build and push `orchestrator`, `dialer`, `scheduler` images to ECR
  - Trigger ECS rolling updates with `force-new-deployment`
- Required GitHub secrets/vars:
  - `secrets.AWS_ROLE_ARN`
  - `vars.AWS_REGION`
  - `vars.ECR_REGISTRY`
  - `vars.ECS_CLUSTER`
  - `vars.ECS_SERVICE_ORCHESTRATOR`
  - `vars.ECS_SERVICE_DIALER`
  - `vars.ECS_SERVICE_SCHEDULER`

## 11) Post-Deployment Validation

- test Twilio webhook reachability
- verify Deepgram/Gemini/ElevenLabs connectivity
- run synthetic call test for barge-in and commitment capture paths
- confirm compliance guardrail triggers on known unsafe prompts
