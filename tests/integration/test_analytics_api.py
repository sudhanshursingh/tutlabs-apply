import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_analytics_api_flow():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Fetch system metrics via API
        res_metrics = await client.get("/api/analytics/metrics")
        assert res_metrics.status_code == 200
        metrics = res_metrics.json()
        assert "total_jobs_ingested" in metrics
        assert "benchmark_accuracy" in metrics
        assert metrics["benchmark_accuracy"]["deduplication_accuracy_pct"] == 100.0

        # 2. Fetch PII-scrubbed audit logs via API
        res_logs = await client.get("/api/analytics/audit_logs")
        assert res_logs.status_code == 200
        logs = res_logs.json()
        assert isinstance(logs, list)
