import pytest
from jobpilot_sources.policy_engine import SourcePolicyEngine

def test_source_policy_engine():
    # Direct ATS Feed -> Permitted Automation Mode
    ats_policy = SourcePolicyEngine.get_policy("direct_ats")
    assert ats_policy["execution_mode"] == "PERMITTED_AUTOMATION"
    assert ats_policy["human_approval_required"] is False
    assert SourcePolicyEngine.is_automation_permitted("direct_ats") is True

    # Naukri -> Human-Assisted Mode (TOS compliance)
    naukri_policy = SourcePolicyEngine.get_policy("naukri")
    assert naukri_policy["execution_mode"] == "HUMAN_ASSISTED"
    assert naukri_policy["human_approval_required"] is True
    assert SourcePolicyEngine.is_automation_permitted("naukri") is False

    # LinkedIn -> Human-Assisted Mode (TOS compliance)
    linkedin_policy = SourcePolicyEngine.get_policy("linkedin")
    assert linkedin_policy["execution_mode"] == "HUMAN_ASSISTED"
    assert linkedin_policy["human_approval_required"] is True
    assert SourcePolicyEngine.is_automation_permitted("linkedin") is False

    # Unknown source -> Defaults to Human-Assisted Mode for safety
    unknown_policy = SourcePolicyEngine.get_policy("unknown_job_board")
    assert unknown_policy["execution_mode"] == "HUMAN_ASSISTED"
    assert unknown_policy["human_approval_required"] is True
