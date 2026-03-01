# Conversation State Machine

## 1) Full State Diagram (Textual)

`ENTRY -> VERIFICATION -> REMINDER -> {OBJECTION | NEGOTIATION | COMMITMENT_CAPTURE | CALLBACK_SCHEDULING | ESCALATION | END_CALL}`

`OBJECTION -> NEGOTIATION`

`NEGOTIATION -> {COMMITMENT_CAPTURE | CALLBACK_SCHEDULING | ESCALATION | END_CALL}`

`COMMITMENT_CAPTURE -> END_CALL`

`CALLBACK_SCHEDULING -> END_CALL`

`ESCALATION -> {CALLBACK_SCHEDULING | END_CALL}`

## 2) Entry State

### Purpose
- establish polite opening
- confirm right party availability
- set neutral context

### Exit Conditions
- customer engages -> `VERIFICATION`
- wrong number confirmed -> `END_CALL`
- silence timeout -> retry prompt, then callback flow

## 3) Verification State

### Required Checks
- name/identity token match (minimal PII)
- do not disclose full debt details before verification

### Transitions
- verified -> `REMINDER`
- mismatch/wrong party -> `END_CALL`
- refusal to verify -> `ESCALATION` or close politely

## 4) Reminder State

### Goal
- communicate due context and immediate action options

### Transitions
- agrees to pay -> `COMMITMENT_CAPTURE`
- says cannot pay -> `OBJECTION`
- asks callback -> `CALLBACK_SCHEDULING`

## 5) Objection States

### Categories
- affordability hardship
- trust/dispute
- timing unavailability
- channel friction

### Handling
- validate concern
- map to structured counter-option
- avoid repeating same script

### Transitions
- resolved objection -> `NEGOTIATION`
- repeated hostility -> `ESCALATION`

## 6) Negotiation State

### Offer Strategy
- Option A: full due today
- Option B: partial today + remainder date
- Option C: short callback slot

### Transition Rules
- exact amount/date given -> `COMMITMENT_CAPTURE`
- no action after two rounds -> `CALLBACK_SCHEDULING`
- abusive/legal conflict -> `ESCALATION`

## 7) Commitment Capture State

### Mandatory Fields
- promised amount
- promised timestamp (IST)
- payment channel
- explicit yes confirmation

### Validation
- amount > 0
- timestamp parseable and future
- confidence threshold >= configured minimum

### Transition
- success -> `END_CALL`
- unclear details -> back to `NEGOTIATION`

## 8) Escalation State

### Triggers
- repeated hostility
- compliance-sensitive dispute
- vulnerability marker
- explicit human request

### Outcome
- supervisor callback slot assignment
- incident audit logging

## 9) End-Call State

### End Reasons
- commitment_captured
- callback_scheduled
- refusal_no_commitment
- wrong_party
- technical_failure

### Closure Rules
- restate next action once
- avoid adding new pressure ask

## 10) Edge Case Transitions

- **Caller switches language repeatedly** -> preserve last stable language for 2 turns before switching.
- **Dual speakers on line** -> request account holder directly, pause disclosure.
- **Noisy environment** -> ask for repeat once, then callback option.
- **Customer says paid already** -> capture txn ref and move to verification callback.
- **Network jitter** -> replay-safe transcript buffering and delayed finalization.

## 11) Timeout Rules

- Interim speech inactivity >3s: gentle nudge
- No response after 2 nudges: callback offer
- No response after callback offer: `END_CALL (silent_termination)`

## 12) Silence Recovery Behavior

### Prompt Ladder
1. "Aapki awaaz clear nahi aa rahi, kya aap mujhe sun pa rahe hain?"
2. "Agar abhi convenient nahi hai, main callback time schedule kar sakti hoon."
3. "Theek hai, main is call ko close kar rahi hoon. Dhanyavaad."

### Logging
- mark silent intervals and retry count
- include in compliance analytics to avoid excessive repeats
