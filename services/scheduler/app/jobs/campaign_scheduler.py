import asyncio
import logging
from datetime import datetime, timezone

import httpx

from app.core.config import settings
from app.repositories.scheduler_repository import SchedulerRepository

logger = logging.getLogger(__name__)


class CampaignSchedulerWorker:
    def __init__(self) -> None:
        self.repo = SchedulerRepository()

    async def run_forever(self) -> None:
        while True:
            try:
                await self._tick()
            except Exception:
                logger.exception('scheduler_tick_failed')
            await asyncio.sleep(settings.scheduler_poll_seconds)

    async def _tick(self) -> None:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        due_callbacks = await self.repo.fetch_due_callbacks(now)
        due_targets = await self.repo.fetch_due_campaign_targets(now)

        if not due_callbacks and not due_targets:
            logger.info('scheduler_idle')
            return

        async with httpx.AsyncClient(timeout=15.0) as client:
            for cb in due_callbacks:
                payload = {
                    'tenant_id': cb.tenant_id,
                    'loan_account_id': cb.loan_account_id,
                    'customer_id': cb.customer_id,
                    'customer_phone_e164': cb.phone_e164,
                }
                response = await client.post(f"{settings.dialer_base_url}/v1/dialer/outbound-call", json=payload)
                response.raise_for_status()
                await self.repo.mark_callback_dispatched(cb.id)

            for target in due_targets:
                payload = {
                    'tenant_id': target.tenant_id,
                    'loan_account_id': target.loan_account_id,
                    'customer_id': target.customer_id,
                    'customer_phone_e164': target.phone_e164,
                }
                response = await client.post(f"{settings.dialer_base_url}/v1/dialer/outbound-call", json=payload)
                response.raise_for_status()
                await self.repo.mark_campaign_target_dispatched(target.id)
