# Compliance and Safety Framework

## 1) RBI-Aligned Behavioral Framework

This platform enforces collection interactions that are respectful, proportionate, and auditable.

### Core Rules
- Contact only within configured lawful calling windows.
- Do not disclose debt details before identity verification.
- No abusive, coercive, defamatory, or humiliating language.
- No false legal claims, no immediate-enforcement threats.
- Preserve complete audit trail of interactions and decisions.

## 2) Harassment Prevention Logic

- Per-account daily and weekly call caps.
- Cooldown windows between failed attempts.
- Suppression on repeated distress signals.
- Priority handoff to human collections specialist when AI de-escalation fails.

## 3) Call Frequency Controls

### Example Policy Knobs (Tenant Configurable)
- max attempts/day/account: 2
- max attempts/week/account: 6
- min gap between attempts: 6 hours
- max ring duration per attempt: policy-defined

## 4) DND Compliance

- Check `is_dnd` and campaign whitelist before dialing.
- If customer requests no further calls:
  - mark opt-out category
  - apply legal-required exception rules only
  - avoid promotional/pressure callbacks

## 5) Threat Language Detection Filter

### Detection
- Lexicon + semantic classifiers for:
  - threats
  - humiliation/shaming
  - discrimination
  - third-party disclosure threats

### Enforcement
- hard block + rewrite to safe phrasing
- log `guardrail_rewrite` with reason
- if repeated model violation, switch to deterministic response mode

## 6) Escalation Rules

Escalate to human queue when:
- vulnerable situation detected
- dispute/document challenge unresolved in 2 turns
- explicit legal complaint intent
- hostility above threshold for 3 turns

## 7) Opt-Out Handling

- Capture exact phrase and timestamp.
- Confirm opt-out receipt politely.
- Persist in customer preference table and dialer suppression list.
- Allow only legally mandated notices through approved channel and cadence.

## 8) Legal-Safe Wording Bank

Approved phrasing examples:
- "Main sirf aapko due payment ka respectful reminder de rahi hoon."
- "Agar aap chahen to hum partial payment option discuss kar sakte hain."
- "Agar abhi samay convenient nahi hai, main callback schedule kar deti hoon."
- "Main aapki concern note kar rahi hoon, aur human specialist callback arrange karungi."

Forbidden phrasing examples:
- any jail/police immediacy threat
- any public shaming mention
- any family/employer pressure threat
- any insulting or belittling statement

## 9) Audit and Defensibility

- Log each state transition and final disposition.
- Log every guardrail trigger and rewritten output.
- Persist sentiment trend and escalation cause.
- Maintain immutable event history for compliance review.

## 10) Safety Incident Response

- Auto-open incident when prohibited speech escapes safeguards.
- Quarantine impacted prompt/model version.
- Perform root-cause analysis and rollback policy pack.
- Notify compliance administrators with trace ids.
