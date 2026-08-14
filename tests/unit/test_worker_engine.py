import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from jobpilot_core.db.database import Base
from jobpilot_worker.worker import BackgroundWorker

@pytest.mark.asyncio
async def test_background_worker_cycle():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    worker = BackgroundWorker()

    async with async_session() as session:
        result = await worker.run_single_worker_cycle(session)
        assert result["status"] == "SUCCESS"
        assert result["cycle_number"] == 1
        assert result["jobs_ingested"] >= 1
        assert "executed_at" in result
