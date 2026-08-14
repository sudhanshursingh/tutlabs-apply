import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_validation_api_flow():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Ingest job via API
        payload = {
            "source": "direct_ats",
            "raw_payload": {
                "id": "val_api_job_001",
                "title": "Senior Java Developer",
                "company": "SecureFin Inc",
                "domain": "securefin.com",
                "location": "Mumbai",
                "description": "Looking for Java Spring Boot engineer."
            }
        }
        res_ingest = await client.post("/api/jobs/ingest", json=payload)
        assert res_ingest.status_code == 200
        job_id = res_ingest.json()["id"]

        # 2. Trigger job validation via API
        res_val = await client.post(f"/api/jobs/{job_id}/validate")
        assert res_val.status_code == 200
        val_data = res_val.json()

        assert val_data["job_id"] == job_id
        assert val_data["company_verified"] is True
        assert val_data["scam_risk_score"] == 0
        assert val_data["freshness_score"] > 0
        assert len(val_data["validation_reasons"]) > 0

        # 3. Get job validation report via API
        res_get = await client.get(f"/api/jobs/{job_id}/validation")
        assert res_get.status_code == 200
        assert res_get.json()["id"] == val_data["id"]
