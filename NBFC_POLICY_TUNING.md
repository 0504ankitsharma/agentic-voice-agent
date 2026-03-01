# NBFC Policy Tuning Guide (Telecom-Quality)

This file explains how to tune behavior quality for real Indian collections operations.

## 1) Where Tuning Lives in Code

- Objection taxonomy and tone adaptation:
  - `services/orchestrator/app/engine/behavior_policy.py`
- Structured turn schema:
  - `services/orchestrator/app/models/schemas.py` (`AgentTurnPlan`)
- Prompt generation + anti-repetition application:
  - `services/orchestrator/app/engine/conversation_orchestrator.py`

## 2) Core Tuning Dimensions

- **Objection detection quality**:
  - Extend `OBJECTION_PATTERNS` with real Hindi/Hinglish variants from call logs.
- **Tone strategy**:
  - `tone_from_sentiment()` controls speech speed, empathy, and negotiation style.
- **Anti-repetition strictness**:
  - Env var: `BEHAVIOR_REPETITION_SIMILARITY_THRESHOLD`.
  - Lower value => more aggressive paraphrasing.
- **State-specific action discipline**:
  - `response_constraints()` controls allowed action and wording by state.

## 3) Recommended NBFC Calibration Process

1. Export 200-500 failed and successful call transcripts.
2. Tag each turn with:
   - objection class
   - sentiment level
   - conversion outcome
3. Expand pattern dictionary for top 20 phrases per objection category.
4. Run A/B test on two policy versions for 3-5 days:
   - KPI-1: commitment capture rate
   - KPI-2: partial payment capture
   - KPI-3: callback conversion
   - Safety: escalation rate, abuse complaints
5. Keep only versions that improve KPI with equal or better compliance metrics.

## 4) Practical Defaults for First Production Pilot

- `BEHAVIOR_REPETITION_SIMILARITY_THRESHOLD=0.80`
- Maximum words per reply: 18-22 (already enforced through prompt rules)
- One direct question per turn
- Mandatory option framing in negotiation turns

## 5) Quality Guardrails

- Never remove compliance constraints from `system_prompt()`.
- Never bypass `ComplianceGuardrail` middleware.
- Keep structured JSON output requirement enabled for deterministic post-processing.

## 6) What to Tune Weekly

- Top new objection phrases
- Misclassified hostile turns
- Repetition guard hit-rate
- Turn count until commitment
- Language-mix drift (Hindi/English proportion)
