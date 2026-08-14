import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_worker_api_flow():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Fetch Worker Status via API
        res_status = await client.get("/api/worker/status")
        assert res_status.status_code == 200
        status_data = res_status.json()
        assert "status" in status_data

        # 2. Trigger Manual Worker Processing Cycle via API
        res_trigger = await client.post("/api/worker/trigger")
        assert res_trigger.status_code == 200
        result = res_trigger.json()
        assert result["status"] == "SUCCESS"
        assert result["jobs_ingested"] >= 1
