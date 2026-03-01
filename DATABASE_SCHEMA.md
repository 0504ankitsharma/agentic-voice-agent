# Database Schema

## 1) PostgreSQL Schema Overview

Database is tenant-aware. Every business table includes `tenant_id` for logical isolation and RLS policy enforcement.

## 2) Core Tables

### tenants
- `id` (PK, varchar64)
- `name` (varchar255)
- `created_at` (timestamp)

### customers
- `id` (PK, uuid)
- `tenant_id` (FK -> tenants.id)
- `full_name` (varchar255)
- `phone_e164` (varchar32)
- `language_pref` (varchar16)
- `timezone` (varchar64)
- `is_dnd` (bool)

### loan_accounts
- `id` (PK, uuid)
- `tenant_id` (FK)
- `customer_id` (FK)
- `account_number` (varchar64)
- `principal_outstanding` (numeric 12,2)
- `overdue_amount` (numeric 12,2)
- `due_date` (timestamp)
- `dpd` (int)
- `risk_band` (varchar16)

### call_sessions
- `id` (PK, uuid)
- `tenant_id` (FK)
- `loan_account_id` (FK)
- `customer_id` (FK)
- `twilio_call_sid` (unique)
- `twilio_stream_sid` (indexed)
- `started_at`, `ended_at`
- `status`, `outcome_code`, `end_reason`
- `transcript` (jsonb summary/snapshot)

### payment_commitments
- `id` (PK, uuid)
- `tenant_id` (FK)
- `call_session_id` (FK)
- `promised_amount` (numeric 12,2)
- `promised_at` (timestamp)
- `channel` (varchar32)
- `confidence` (float)
- `fulfilled` (bool)

### callback_schedules
- `id` (PK, uuid)
- `tenant_id` (FK)
- `call_session_id` (FK)
- `scheduled_at` (timestamp)
- `timezone` (varchar64)
- `reason` (varchar128)
- `status` (varchar32)

### sentiment_tracking
- `id` (PK, uuid)
- `tenant_id` (FK)
- `call_session_id` (FK)
- `ts` (timestamp)
- `polarity`, `frustration`, `cooperation`, `urgency` (float)

### audit_logs
- `id` (PK, uuid)
- `tenant_id` (indexed)
- `call_session_id` (indexed)
- `event_type` (varchar64)
- `event_payload` (jsonb)
- `created_at` (timestamp)

## 3) Multi-Tenant Isolation Strategy

- Mandatory `tenant_id` on all entities.
- PostgreSQL RLS per table with `current_setting('app.tenant_id')`.
- Application sets tenant context per request/session.
- Cross-tenant query blocked by policy, not only app code.

## 4) Indexing Strategy

- `customers(tenant_id, phone_e164)` for lookup on outbound dial plan.
- `loan_accounts(tenant_id, account_number)` for agent context fetch.
- `call_sessions(tenant_id, started_at)` for ops dashboards.
- `payment_commitments(tenant_id, promised_at)` for promise tracking pipeline.
- `callback_schedules(tenant_id, scheduled_at)` for scheduler worker scanning.
- `audit_logs(tenant_id, created_at)` recommended for compliance audits.

## 5) Data Retention Guidance

- Raw turn-level transcripts in Redis hot store for 7 days.
- PostgreSQL transcript summary for long-term reporting.
- Audit logs immutable and retained per legal policy.

## 6) Analytical Extensions

Recommended materialized views:
- commitment conversion by tenant/date
- p95 response latency by provider
- hostility and escalation frequency by campaign
