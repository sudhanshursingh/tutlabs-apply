import pytest
from jobpilot_validation.fraud_detector import FraudDetector

def test_fraud_detector_scam_signals():
    # Legitimate job
    legit_job = {
        "title": "Senior Java Developer",
        "company_name": "Fintech Solutions Inc",
        "description": "Building payment microservices in Spring Boot.",
        "salary_min": 1400000,
        "salary_max": 1800000,
        "experience_min": 2,
        "source_url": "https://careers.fintech.com/job/101"
    }
    risk, is_scam, signals = FraudDetector.calculate_scam_risk(legit_job)
    assert risk <= 20
    assert is_scam is False

    # Scam job with registration fee request
    scam_job_fee = {
        "title": "Data Entry Specialist",
        "company_name": "No Company LLC",
        "description": "Pay registration fee of ₹1,000 to process your offer letter immediately.",
        "source_url": "http://scam-site.xyz/pay"
    }
    risk_fee, is_scam_fee, signals_fee = FraudDetector.calculate_scam_risk(scam_job_fee)
    assert risk_fee >= 60
    assert is_scam_fee is True
    assert any("Payment or fee request" in s for s in signals_fee)

    # Scam job with guaranteed job and salary anomaly
    scam_job_anomaly = {
        "title": "Earn ₹50,000/day Guaranteed Placement",
        "company_name": "QuickCash",
        "description": "Guaranteed job placement with no interview required.",
        "experience_min": 0,
        "salary_max": 10000000
    }
    risk_anom, is_scam_anom, signals_anom = FraudDetector.calculate_scam_risk(scam_job_anomaly)
    assert risk_anom >= 60
    assert is_scam_anom is True
