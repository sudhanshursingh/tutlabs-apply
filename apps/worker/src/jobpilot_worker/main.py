import asyncio
import logging
from jobpilot_core.db.database import get_db, init_db
from jobpilot_worker.worker import worker_instance

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("jobpilot_worker")

async def main():
    logger.info("Initializing JobPilot Worker Engine...")
    await init_db()

    async for db in get_db():
        result = await worker_instance.run_single_worker_cycle(db)
        logger.info(f"Worker cycle finished: {result}")
        break

if __name__ == "__main__":
    asyncio.run(main())
