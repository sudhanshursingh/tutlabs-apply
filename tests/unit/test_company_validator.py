import pytest
from jobpilot_validation.company_validator import CompanyValidator

def test_company_validator():
    # Legitimate corporate domain
    is_v, score, signals = CompanyValidator.validate_company("Fintech Corp", "fintech.com", "recruiter@fintech.com")
    assert is_v is True
    assert score >= 80

    # Suspicious .xyz domain
    is_v_xyz, score_xyz, signals_xyz = CompanyValidator.validate_company("Acme", "acme-jobs.xyz")
    assert score_xyz < 80
    assert any("Suspicious top-level domain" in s for s in signals_xyz)

    # Free email provider used by corporate recruiter
    is_v_gmail, score_gmail, signals_gmail = CompanyValidator.validate_company("TechCorp", "techcorp.com", "hr.techcorp@gmail.com")
    assert any("Free email provider" in s for s in signals_gmail)
