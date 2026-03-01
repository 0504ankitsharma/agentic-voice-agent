CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS campaigns (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  name VARCHAR(255) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'active',
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS campaign_targets (
  id UUID PRIMARY KEY,
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  campaign_id UUID NOT NULL REFERENCES campaigns(id),
  loan_account_id UUID NOT NULL REFERENCES loan_accounts(id),
  customer_id UUID NOT NULL REFERENCES customers(id),
  next_attempt_at TIMESTAMP NOT NULL DEFAULT NOW(),
  last_attempt_at TIMESTAMP,
  status VARCHAR(32) NOT NULL DEFAULT 'pending',
  attempt_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS call_attempts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id VARCHAR(64) NOT NULL REFERENCES tenants(id),
  loan_account_id UUID NOT NULL REFERENCES loan_accounts(id),
  customer_id UUID NOT NULL REFERENCES customers(id),
  to_phone VARCHAR(32) NOT NULL,
  twilio_call_sid VARCHAR(64),
  status VARCHAR(32) NOT NULL,
  status_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_campaign_targets_tenant_next_attempt ON campaign_targets(tenant_id, next_attempt_at);
CREATE INDEX IF NOT EXISTS idx_call_attempts_tenant_customer_created ON call_attempts(tenant_id, customer_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_call_attempts_twilio_call_sid ON call_attempts(twilio_call_sid);
