import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_candidate_api_flow():
    # Reset DB tables for test isolation
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Create candidate profile via API
        profile_payload = {
            "id": "cand_api_1",
            "full_name": "API Candidate",
            "email": "api@example.com",
            "phone": "+919876543210",
            "current_location": "Pune",
            "preferred_locations": ["Pune", "Remote"],
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000,
            "work_authorization": "India Resident"
        }
        res = await client.post("/api/candidate/profile", json=profile_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == "cand_api_1"
        assert data["full_name"] == "API Candidate"

        # 2. Get candidate profile
        res_get = await client.get("/api/candidate/profile/cand_api_1")
        assert res_get.status_code == 200
        assert res_get.json()["email"] == "api@example.com"

        # 3. Import raw resume facts
        import_payload = {
            "candidate_id": "cand_api_1",
            "raw_text": "Skilled in Python, FastAPI, and Playwright automation. Handled 10+ microservices releases.",
            "auto_verify": False
        }
        res_import = await client.post("/api/candidate/facts/import", json=import_payload)
        assert res_import.status_code == 200
        imported_facts = res_import.json()
        assert len(imported_facts) > 0

        # 4. Verify verified_only filter returns 0 facts initially
        res_facts_unverified = await client.get("/api/candidate/facts/cand_api_1?verified_only=true")
        assert res_facts_unverified.status_code == 200
        assert len(res_facts_unverified.json()) == 0

        # 5. Mark first fact as verified via API
        first_fact_id = imported_facts[0]["id"]
        res_verify = await client.patch(f"/api/candidate/facts/{first_fact_id}/verify", json={"verified": True})
        assert res_verify.status_code == 200
        assert res_verify.json()["verified"] is True

        # 6. Verify verified_only filter returns 1 fact now
        res_facts_verified = await client.get("/api/candidate/facts/cand_api_1?verified_only=true")
        assert res_facts_verified.status_code == 200
        assert len(res_facts_verified.json()) == 1
        assert res_facts_verified.json()[0]["id"] == first_fact_id
