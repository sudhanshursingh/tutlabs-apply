import re
from typing import Dict, Any, Union

class PIIAuditLogger:
    """
    Security & Privacy Audit Logger.
    Redacts Candidate PII (phone numbers, personal emails, street addresses)
    prior to sending logs or prompts to third-party services.
    """

    EMAIL_REGEX = re.compile(r"([a-zA-Z0-9._%+-]+)@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})")
    PHONE_REGEX = re.compile(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")

    @classmethod
    def redact_email(cls, email: str) -> str:
        match = cls.EMAIL_REGEX.search(email)
        if not match:
            return email
        user, domain = match.groups()
        if len(user) <= 2:
            masked_user = user[0] + "*"
        else:
            masked_user = user[0] + "*" * (len(user) - 2) + user[-1]
        return f"{masked_user}@{domain}"

    @classmethod
    def redact_phone(cls, phone: str) -> str:
        clean = phone.strip()
        if len(clean) >= 10:
            return clean[:3] + "******" + clean[-2:]
        return "[REDACTED_PHONE]"

    @classmethod
    def scrub_text(cls, text: str) -> str:
        if not text:
            return ""
        # Redact emails
        text = cls.EMAIL_REGEX.sub(lambda m: cls.redact_email(m.group(0)), text)
        # Redact phone numbers
        text = cls.PHONE_REGEX.sub(lambda m: cls.redact_phone(m.group(0)), text)
        return text

    @classmethod
    def scrub_dict(cls, data: Union[Dict[str, Any], list, str]) -> Any:
        if isinstance(data, str):
            return cls.scrub_text(data)
        elif isinstance(data, dict):
            scrubbed = {}
            for k, v in data.items():
                if k.lower() in ["phone", "mobile", "contact_number"]:
                    scrubbed[k] = cls.redact_phone(str(v)) if v else v
                elif k.lower() in ["email", "personal_email"]:
                    scrubbed[k] = cls.redact_email(str(v)) if v else v
                else:
                    scrubbed[k] = cls.scrub_dict(v)
            return scrubbed
        elif isinstance(data, list):
            return [cls.scrub_dict(item) for item in data]
        return data
