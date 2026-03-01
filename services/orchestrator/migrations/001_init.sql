CREATE TABLE IF NOT EXISTS tenants (
  id VARCHAR(64) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS customers (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  full_name VARCHAR(255) NOT NULL,
  phone_e164 VARCHAR(32) NOT NULL,
  language_pref VARCHAR(16) NOT NULL DEFAULT 'hi-IN',
  timezone VARCHAR(64) NOT NULL DEFAULT 'Asia/Kolkata',
  is_dnd BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS loan_accounts (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  customer_id UUID NOT NULL REFERENCES customers(id),
  account_number VARCHAR(64) NOT NULL,
  principal_outstanding NUMERIC(12,2) NOT NULL,
  overdue_amount NUMERIC(12,2) NOT NULL,
  due_date TIMESTAMP NOT NULL,
  dpd INTEGER NOT NULL DEFAULT 0,
  risk_band VARCHAR(16) NOT NULL DEFAULT 'medium'
);

CREATE TABLE IF NOT EXISTS call_sessions (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  loan_account_id UUID NOT NULL REFERENCES loan_accounts(id),
  customer_id UUID NOT NULL REFERENCES customers(id),
  twilio_call_sid VARCHAR(64) NOT NULL UNIQUE,
  twilio_stream_sid VARCHAR(64),
  started_at TIMESTAMP NOT NULL DEFAULT NOW(),
  ended_at TIMESTAMP,
  end_reason VARCHAR(64) NOT NULL DEFAULT 'in_progress',
  status VARCHAR(32) NOT NULL DEFAULT 'live',
  outcome_code VARCHAR(64) NOT NULL DEFAULT 'unknown',
  transcript JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS payment_commitments (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  call_session_id UUID NOT NULL REFERENCES call_sessions(id),
  promised_amount NUMERIC(12,2) NOT NULL,
  promised_at TIMESTAMP NOT NULL,
  channel VARCHAR(32) NOT NULL,
  confidence FLOAT NOT NULL DEFAULT 0,
  fulfilled BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS sentiment_tracking (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  call_session_id UUID NOT NULL REFERENCES call_sessions(id),
  ts TIMESTAMP NOT NULL DEFAULT NOW(),
  polarity FLOAT NOT NULL DEFAULT 0,
  frustration FLOAT NOT NULL DEFAULT 0,
  cooperation FLOAT NOT NULL DEFAULT 0,
  urgency FLOAT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS callback_schedules (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  call_session_id UUID NOT NULL REFERENCES call_sessions(id),
  scheduled_at TIMESTAMP NOT NULL,
  timezone VARCHAR(64) NOT NULL DEFAULT 'Asia/Kolkata',
  reason VARCHAR(128) NOT NULL DEFAULT 'customer_requested',
  status VARCHAR(32) NOT NULL DEFAULT 'scheduled'
);

CREATE TABLE IF NOT EXISTS audit_logs (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL,
  call_session_id VARCHAR(64),
  event_type VARCHAR(64) NOT NULL,
  event_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_customer_tenant_phone ON customers(tenant_id, phone_e164);
CREATE INDEX IF NOT EXISTS idx_loan_tenant_account_number ON loan_accounts(tenant_id, account_number);
CREATE INDEX IF NOT EXISTS idx_call_tenant_started_at ON call_sessions(tenant_id, started_at);
CREATE INDEX IF NOT EXISTS idx_commitment_tenant_promised_at ON payment_commitments(tenant_id, promised_at);
CREATE INDEX IF NOT EXISTS idx_callback_tenant_scheduled_at ON callback_schedules(tenant_id, scheduled_at);
