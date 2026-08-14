# JobPilot Source Policies & Platform Execution Framework

This document specifies the **Source Adapter Architecture** and **Source Execution Policy Engine** for **JobPilot**. 

---

## 1. Core Architecture Principles

JobPilot treats external job portals and company career pages as **interchangeable adapters** wrapped in platform-specific compliance policies. Core application logic and candidate data are completely decoupled from individual job sites.

```
JobSourceAdapter (Abstract Base Interface)
├── DirectATSAdapter         [Policy: Permitted Automation Mode]
├── PermittedFeedAdapter     [Policy: Permitted Automation Mode]
├── NaukriAdapter            [Policy: Permitted / Human-Assisted]
├── IndeedAdapter            [Policy: Prohibited Automated Submit -> Human-Assisted]
└── LinkedInAdapter          [Policy: Prohibited Automated Submit -> Human-Assisted]
```

---

## 2. Platform Compliance Matrix

| Job Source | Discovery Policy | Application Automation Policy | CAPTCHA / OTP Action | Human Approval Required? |
| :--- | :--- | :--- | :--- | :--- |
| **Direct ATS Pages** (Lever, Workday, Greenhouse) | Permitted API / Career Page Indexing | **Permitted Automation** (with human review stop) | Pause & Notify | Yes (Pre-submit review) |
| **Permitted Job Feeds** | Official API / Authorized RSS | **Permitted Automation** | Pause & Notify | Yes (Pre-submit review) |
| **Naukri** | Permitted Feed / Manual Import | **Human-Assisted Mode** | Pause for Human | Yes |
| **Indeed** | Permitted Feed / Manual Import | **Human-Assisted Mode** | Pause for Human | Yes |
| **LinkedIn** | Manual Import / Permitted Direct Link | **Human-Assisted Mode** (Automation prohibited by TOS) | Pause for Human | Yes (Mandatory) |

---

## 3. `SourcePolicy` Configuration Schema

Every platform adapter relies on a strict YAML/JSON policy definition stored in `docs/source-policies/`.

```yaml
source_id: linkedin
display_name: "LinkedIn Jobs"
compliance_notes: "LinkedIn Terms of Service prohibit third-party automated access/scraping."

discovery:
  method: manual_import_or_permitted_link
  official_api_available: false
  automated_scraping: prohibited

application:
  automation_level: prohibited
  execution_mode: human_assisted
  max_daily_submissions: 10

captcha:
  action: pause_and_notify

otp:
  action: request_human_input

submission:
  requires_human_confirmation: true
  auto_click_submit: false
```

---

## 4. `JobSourceAdapter` Interface Contract (Python)

```python
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class JobSourceAdapter(ABC):
    
    @abstractmethod
    async def discover(self, query_params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover raw job postings from permitted feeds or portals."""
        pass
        
    @abstractmethod
    def normalize(self, raw_job: Dict[str, Any]) -> Dict[str, Any]:
        """Convert raw platform payload into normalized Job schema."""
        pass
        
    @abstractmethod
    async def validate_source_job(self, job_id: str) -> bool:
        """Verify listing freshness and check if job is still active."""
        pass

    @abstractmethod
    def get_execution_policy(self) -> Dict[str, Any]:
        """Return the strict SourcePolicy rule set."""
        pass
        
    @abstractmethod
    async def prepare_application(self, job_data: Dict[str, Any], candidate_facts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Pre-fill application fields and attach tailored resume PDF."""
        pass
        
    @abstractmethod
    async def execute(self, application_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute submission or spawn HumanTask depending on policy."""
        pass

    @abstractmethod
    async def verify_submission(self, application_id: str) -> Dict[str, Any]:
        """Verify confirmation page, capturing evidence and application ID."""
        pass
```
