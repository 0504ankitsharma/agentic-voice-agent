import asyncio

from app.core.logging import configure_logging
from app.jobs.campaign_scheduler import CampaignSchedulerWorker


async def main() -> None:
    configure_logging()
    worker = CampaignSchedulerWorker()
    await worker.run_forever()


if __name__ == '__main__':
    asyncio.run(main())
