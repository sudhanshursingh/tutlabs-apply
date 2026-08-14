import pytest
from jobpilot_security.audit_logger import PIIAuditLogger

def test_pii_audit_logger_redaction():
    # 1. Test email redaction
    raw_email = "candidate.john@example.com"
    redacted_email = PIIAuditLogger.redact_email(raw_email)
    assert "john" not in redacted_email
    assert redacted_email.endswith("@example.com")

    # 2. Test phone number redaction
    raw_phone = "+919876543210"
    redacted_phone = PIIAuditLogger.redact_phone(raw_phone)
    assert "987654" not in redacted_phone
    assert redacted_phone.startswith("+91")

    # 3. Test dict recursive PII scrubbing
    raw_payload = {
        "candidate_id": "cand_101",
        "email": "personal.candidate@gmail.com",
        "phone": "+919876543210",
        "nested": {
            "contact_email": "hr.recruiter@company.com",
            "notes": "Candidate called from +919876543210."
        }
    }
    scrubbed = PIIAuditLogger.scrub_dict(raw_payload)
    assert "personal.candidate" not in scrubbed["email"]
    assert "987654" not in scrubbed["phone"]
    assert "hr.recruiter" not in scrubbed["nested"]["contact_email"]
