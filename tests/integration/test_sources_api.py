import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app

@pytest.mark.asyncio
async def test_sources_api_flow():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Get Source Compliance Policies Matrix
        res_policies = await client.get("/api/sources/policies")
        assert res_policies.status_code == 200
        policies = res_policies.json()
        assert len(policies) >= 4

        # Check Direct ATS policy in API response
        ats_p = next(p for p in policies if "Direct ATS" in p["source_name"])
        assert ats_p["execution_mode"] == "PERMITTED_AUTOMATION"

        # Check Naukri policy in API response
        naukri_p = next(p for p in policies if p["source_name"] == "Naukri")
        assert naukri_p["execution_mode"] == "HUMAN_ASSISTED"
        assert naukri_p["human_approval_required"] is True

        # 2. Execute Direct ATS Adapter via API
        apply_payload = {
            "candidate_id": "cand_api_source",
            "job_id": "job_ats_001",
            "resume_pdf_path": "data/generated_resumes/test.pdf"
        }
        res_ats = await client.post("/api/sources/direct_ats/apply", json=apply_payload)
        assert res_ats.status_code == 200
        assert res_ats.json()["status"] == "SUBMITTED"

        # 3. Execute Naukri Adapter via API (Returns Human Task)
        res_naukri = await client.post("/api/sources/naukri/apply", json=apply_payload)
        assert res_naukri.status_code == 200
        assert res_naukri.json()["status"] == "HUMAN_INTERVENTION_REQUIRED"
        assert "human_task" in res_naukri.json()
