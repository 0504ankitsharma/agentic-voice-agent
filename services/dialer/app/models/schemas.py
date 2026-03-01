from pydantic import BaseModel, Field


class OutboundCallRequest(BaseModel):
    tenant_id: str
    loan_account_id: str
    customer_id: str
    customer_phone_e164: str = Field(..., pattern=r'^\+[1-9]\d{6,14}$')


class OutboundCallResponse(BaseModel):
    status: str
    call_sid: str
