import pytest
from jobpilot_sources.direct_ats import DirectATSAdapter
from jobpilot_sources.naukri import NaukriAdapter
from jobpilot_sources.linkedin import LinkedInAdapter

def test_source_adapters_execution():
    app_data = {
        "job_id": "test_job_101",
        "candidate_id": "test_cand_101",
        "resume_pdf_path": "data/generated_resumes/test.pdf"
    }

    # 1. DirectATSAdapter -> Submits automatically via Permitted Automation
    ats_adapter = DirectATSAdapter()
    res_ats = ats_adapter.apply(app_data)
    assert res_ats["status"] == "SUBMITTED"
    assert res_ats["execution_mode"] == "PERMITTED_AUTOMATION"
    assert res_ats["submission_confidence"] == 0.98

    # 2. NaukriAdapter -> Pauses for Human Review (Strict TOS Compliance)
    naukri_adapter = NaukriAdapter()
    res_naukri = naukri_adapter.apply(app_data)
    assert res_naukri["status"] == "HUMAN_INTERVENTION_REQUIRED"
    assert res_naukri["execution_mode"] == "HUMAN_ASSISTED"
    assert "human_task" in res_naukri
    assert res_naukri["human_task"]["task_type"] == "SUBMIT"

    # 3. LinkedInAdapter -> Pauses for Human Review (Strict TOS Compliance)
    linkedin_adapter = LinkedInAdapter()
    res_linkedin = linkedin_adapter.apply(app_data)
    assert res_linkedin["status"] == "HUMAN_INTERVENTION_REQUIRED"
    assert res_linkedin["execution_mode"] == "HUMAN_ASSISTED"
    assert "human_task" in res_linkedin
