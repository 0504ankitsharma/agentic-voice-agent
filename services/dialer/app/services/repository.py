from app.core.db import get_pool


class DialerRepository:
    async def enqueue_call_attempt(self, tenant_id: str, loan_account_id: str, customer_id: str, to_phone: str) -> None:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO call_attempts (tenant_id, loan_account_id, customer_id, to_phone, status)
                VALUES ($1, $2::uuid, $3::uuid, $4, 'dialing')
                """,
                tenant_id,
                loan_account_id,
                customer_id,
                to_phone,
            )

    async def set_call_sid(self, tenant_id: str, customer_id: str, call_sid: str) -> None:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                WITH latest AS (
                    SELECT id
                    FROM call_attempts
                    WHERE tenant_id = $2
                      AND customer_id = $3::uuid
                      AND status = 'dialing'
                    ORDER BY created_at DESC
                    LIMIT 1
                )
                UPDATE call_attempts ca
                SET twilio_call_sid = $1, status = 'initiated', updated_at = NOW()
                FROM latest
                WHERE ca.id = latest.id
                """,
                call_sid,
                tenant_id,
                customer_id,
            )

    async def update_status(self, call_sid: str, status: str, raw_payload: str) -> None:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE call_attempts
                SET status = $1, status_payload = $2::jsonb, updated_at = NOW()
                WHERE twilio_call_sid = $3
                """,
                status,
                raw_payload,
                call_sid,
            )
