from dataclasses import dataclass
from datetime import datetime

from app.core.db import get_pool


@dataclass
class DueCallback:
    id: str
    tenant_id: str
    loan_account_id: str
    customer_id: str
    phone_e164: str


@dataclass
class CampaignTarget:
    id: str
    tenant_id: str
    loan_account_id: str
    customer_id: str
    phone_e164: str


class SchedulerRepository:
    async def fetch_due_callbacks(self, now: datetime) -> list[DueCallback]:
        pool = await get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT cb.id::text,
                       cb.tenant_id,
                       cs.loan_account_id::text,
                       cs.customer_id::text,
                       c.phone_e164
                FROM callback_schedules cb
                JOIN call_sessions cs ON cs.id = cb.call_session_id
                JOIN customers c ON c.id = cs.customer_id
                WHERE cb.status = 'scheduled'
                  AND cb.scheduled_at <= $1
                ORDER BY cb.scheduled_at ASC
                LIMIT 200
                """,
                now,
            )

        return [
            DueCallback(
                id=r['id'],
                tenant_id=r['tenant_id'],
                loan_account_id=r['loan_account_id'],
                customer_id=r['customer_id'],
                phone_e164=r['phone_e164'],
            )
            for r in rows
        ]

    async def mark_callback_dispatched(self, callback_id: str) -> None:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE callback_schedules
                SET status = 'dispatched'
                WHERE id = $1::uuid
                """,
                callback_id,
            )

    async def fetch_due_campaign_targets(self, now: datetime) -> list[CampaignTarget]:
        pool = await get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT ct.id::text,
                       ct.tenant_id,
                       ct.loan_account_id::text,
                       ct.customer_id::text,
                       c.phone_e164
                FROM campaign_targets ct
                JOIN customers c ON c.id = ct.customer_id
                WHERE ct.status = 'pending'
                  AND ct.next_attempt_at <= $1
                ORDER BY ct.next_attempt_at ASC
                LIMIT 200
                """,
                now,
            )

        return [
            CampaignTarget(
                id=r['id'],
                tenant_id=r['tenant_id'],
                loan_account_id=r['loan_account_id'],
                customer_id=r['customer_id'],
                phone_e164=r['phone_e164'],
            )
            for r in rows
        ]

    async def mark_campaign_target_dispatched(self, target_id: str) -> None:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE campaign_targets
                SET status = 'dialed', last_attempt_at = NOW(), attempt_count = attempt_count + 1
                WHERE id = $1::uuid
                """,
                target_id,
            )
