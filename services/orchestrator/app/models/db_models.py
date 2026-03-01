from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Tenant(Base):
    __tablename__ = 'tenants'

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Customer(Base):
    __tablename__ = 'customers'

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    tenant_id: Mapped[str] = mapped_column(ForeignKey('tenants.id'), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone_e164: Mapped[str] = mapped_column(String(32), nullable=False)
    language_pref: Mapped[str] = mapped_column(String(16), default='hi-IN')
    timezone: Mapped[str] = mapped_column(String(64), default='Asia/Kolkata')
    is_dnd: Mapped[bool] = mapped_column(Boolean, default=False)


class LoanAccount(Base):
    __tablename__ = 'loan_accounts'

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    tenant_id: Mapped[str] = mapped_column(ForeignKey('tenants.id'), nullable=False, index=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey('customers.id'), nullable=False, index=True)
    account_number: Mapped[str] = mapped_column(String(64), nullable=False)
    principal_outstanding: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    overdue_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    dpd: Mapped[int] = mapped_column(Integer, default=0)
    risk_band: Mapped[str] = mapped_column(String(16), default='medium')


class CallSession(Base):
    __tablename__ = 'call_sessions'

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    tenant_id: Mapped[str] = mapped_column(ForeignKey('tenants.id'), nullable=False, index=True)
    loan_account_id: Mapped[str] = mapped_column(ForeignKey('loan_accounts.id'), nullable=False, index=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey('customers.id'), nullable=False, index=True)
    twilio_call_sid: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    twilio_stream_sid: Mapped[str] = mapped_column(String(64), nullable=True, index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    end_reason: Mapped[str] = mapped_column(String(64), default='in_progress')
    status: Mapped[str] = mapped_column(String(32), default='live')
    outcome_code: Mapped[str] = mapped_column(String(64), default='unknown')
    transcript: Mapped[dict] = mapped_column(JSONB, default=dict)


class PaymentCommitmentRecord(Base):
    __tablename__ = 'payment_commitments'

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    tenant_id: Mapped[str] = mapped_column(ForeignKey('tenants.id'), nullable=False, index=True)
    call_session_id: Mapped[str] = mapped_column(ForeignKey('call_sessions.id'), nullable=False, index=True)
    promised_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    promised_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    fulfilled: Mapped[bool] = mapped_column(Boolean, default=False)


class CallbackSchedule(Base):
    __tablename__ = 'callback_schedules'

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    tenant_id: Mapped[str] = mapped_column(ForeignKey('tenants.id'), nullable=False, index=True)
    call_session_id: Mapped[str] = mapped_column(ForeignKey('call_sessions.id'), nullable=False, index=True)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default='Asia/Kolkata')
    reason: Mapped[str] = mapped_column(String(128), default='customer_requested')
    status: Mapped[str] = mapped_column(String(32), default='scheduled')


class SentimentTracking(Base):
    __tablename__ = 'sentiment_tracking'

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    tenant_id: Mapped[str] = mapped_column(ForeignKey('tenants.id'), nullable=False, index=True)
    call_session_id: Mapped[str] = mapped_column(ForeignKey('call_sessions.id'), nullable=False, index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    polarity: Mapped[float] = mapped_column(Float, default=0.0)
    frustration: Mapped[float] = mapped_column(Float, default=0.0)
    cooperation: Mapped[float] = mapped_column(Float, default=0.0)
    urgency: Mapped[float] = mapped_column(Float, default=0.0)


class AuditLog(Base):
    __tablename__ = 'audit_logs'

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    call_session_id: Mapped[str] = mapped_column(String(64), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    event_payload: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


Index('idx_customer_tenant_phone', Customer.tenant_id, Customer.phone_e164)
Index('idx_loan_tenant_account_number', LoanAccount.tenant_id, LoanAccount.account_number)
Index('idx_call_tenant_started_at', CallSession.tenant_id, CallSession.started_at)
Index('idx_commitment_tenant_promised_at', PaymentCommitmentRecord.tenant_id, PaymentCommitmentRecord.promised_at)
Index('idx_callback_tenant_scheduled_at', CallbackSchedule.tenant_id, CallbackSchedule.scheduled_at)
