# JobPilot Database & Data Models Specification

This document details the database schema, table structures, relationships, and JSON models for **JobPilot**. The data layer supports SQLite for local MVP development and Supabase / PostgreSQL for production deployment.

---

## 1. Entity Relationship Overview

```
 candidate_profiles ───1:N─── candidate_facts
        │
        ├───1:N─── master_resumes ───1:N─── resume_versions
        │                                         │
        ▼                                         ▼
   applications ◄────────────1:1──────────── application_plans
        │
        ├───1:N─── application_events
        ├───1:N─── application_answers
        ├───1:N─── application_documents
        └───1:N─── human_tasks
        ▲
        │
      jobs ◄───1:1─── job_matches
        │
        ├───1:1─── job_validations
        ├───1:N─── job_snapshots
        └───N:1─── companies
```

---

## 2. Core Tables Specification

### 2.1 `candidate_profiles`
Stores the candidate's core profile preferences and demographic details.
```sql
CREATE TABLE candidate_profiles (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    current_location TEXT NOT NULL,
    preferred_locations TEXT NOT NULL, -- JSON list: ["Mumbai", "Pune", "Bangalore", "Remote"]
    total_experience_months INTEGER NOT NULL,
    target_roles TEXT NOT NULL,       -- JSON list: ["Java Developer", "Backend Developer", "SDET"]
    target_min_salary INTEGER NOT NULL, -- e.g. 1200000 (INR)
    target_max_salary INTEGER,        -- e.g. 1800000 (INR)
    preferred_company_types TEXT,      -- JSON list: ["Product", "Fintech", "SaaS"]
    work_authorization TEXT NOT NULL, -- e.g. "India Resident"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2.2 `candidate_facts` (Verified Fact Store)
Stores individual verifiable claims. **Only facts with `verified = TRUE` may be used in AI resume generation.**
```sql
CREATE TABLE candidate_facts (
    id TEXT PRIMARY KEY,
    candidate_id TEXT NOT NULL REFERENCES candidate_profiles(id),
    category TEXT NOT NULL,           -- "skill", "employer", "achievement", "education", "project", "certification"
    value TEXT NOT NULL,              -- e.g. "Handled 20+ production releases" or "Java 17"
    source TEXT NOT NULL,             -- "candidate_resume", "candidate_input", "github"
    verified BOOLEAN DEFAULT FALSE,   -- Mandatory gate for LLM resume builder
    confidence REAL DEFAULT 1.0,
    allowed_to_use BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2.3 `jobs`
Stores normalized job listings.
```sql
CREATE TABLE jobs (
    id TEXT PRIMARY KEY,
    source TEXT NOT NULL,             -- "naukri", "linkedin", "direct_ats", "indeed"
    source_job_id TEXT NOT NULL,
    source_url TEXT NOT NULL,
    title TEXT NOT NULL,
    company_name TEXT NOT NULL,
    company_domain TEXT,
    location TEXT NOT NULL,
    remote_type TEXT NOT NULL,        -- "onsite", "hybrid", "remote"
    experience_min INTEGER DEFAULT 0,
    experience_max INTEGER,
    salary_min INTEGER,
    salary_max INTEGER,
    description TEXT NOT NULL,
    required_skills TEXT NOT NULL,   -- JSON list
    employment_type TEXT NOT NULL,    -- "full_time", "contract"
    posted_at TIMESTAMP,
    deadline TIMESTAMP,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_verified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL              -- "DISCOVERED", "NORMALIZED", "VALIDATED", "QUALIFIED", "REJECTED", "EXPIRED"
);
```

### 2.4 `job_validations`
Stores legitimacy, freshness, and fraud verification metrics.
```sql
CREATE TABLE job_validations (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL REFERENCES jobs(id),
    freshness_score INTEGER NOT NULL,  -- 0 to 100
    company_verified BOOLEAN NOT NULL,
    scam_risk_score INTEGER NOT NULL,  -- 0 to 100 (0-20 low, 61+ block)
    is_expired BOOLEAN DEFAULT FALSE,
    is_duplicate BOOLEAN DEFAULT FALSE,
    duplicate_of_job_id TEXT REFERENCES jobs(id),
    validation_reasons TEXT NOT NULL,  -- JSON list of pass/fail signals
    validated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2.5 `job_matches`
Stores Candidate $\leftrightarrow$ JD match evaluation.
```sql
CREATE TABLE job_matches (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL REFERENCES jobs(id),
    candidate_id TEXT NOT NULL REFERENCES candidate_profiles(id),
    overall_match_score REAL NOT NULL, -- 0 to 100
    skill_score REAL NOT NULL,
    experience_score REAL NOT NULL,
    role_score REAL NOT NULL,
    domain_score REAL NOT NULL,
    location_score REAL NOT NULL,
    compensation_score REAL NOT NULL,
    seniority_score REAL NOT NULL,
    decision TEXT NOT NULL,            -- "PRIORITY" (90-100), "HIGH" (80-89), "MEDIUM" (70-79), "REJECT" (<60)
    matched_requirements TEXT NOT NULL,-- JSON list
    missing_requirements TEXT NOT NULL,-- JSON list
    hard_rejection_reason TEXT,       -- e.g. "Experience gap exceeds tolerance"
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2.6 `applications`
Master application state tracking.
```sql
CREATE TABLE applications (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL REFERENCES jobs(id),
    candidate_id TEXT NOT NULL REFERENCES candidate_profiles(id),
    source TEXT NOT NULL,
    resume_version_id TEXT NOT NULL,
    match_score REAL NOT NULL,
    validation_score REAL NOT NULL,
    application_method TEXT NOT NULL,  -- "PERMITTED_AUTOMATION", "HUMAN_ASSISTED"
    status TEXT NOT NULL,             -- "CREATED", "PREPARING", "READY_FOR_REVIEW", "HUMAN_REVIEW", "EXECUTING", "SUBMITTED", "VERIFIED", "FAILED"
    submitted_at TIMESTAMP,
    submission_confidence REAL,       -- 0.0 to 1.0 (e.g. 0.97 evidence confidence)
    external_application_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2.7 `human_tasks`
Queues actions requiring candidate intervention.
```sql
CREATE TABLE human_tasks (
    id TEXT PRIMARY KEY,
    application_id TEXT NOT NULL REFERENCES applications(id),
    task_type TEXT NOT NULL,           -- "LOGIN", "CAPTCHA", "OTP", "REVIEW", "SCREENING_QUESTION", "SUBMIT"
    instructions TEXT NOT NULL,
    screenshot_path TEXT,
    target_url TEXT NOT NULL,
    priority TEXT NOT NULL,            -- "HIGH", "MEDIUM", "LOW"
    status TEXT NOT NULL,              -- "PENDING", "IN_PROGRESS", "COMPLETED", "SKIPPED"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);
```

### 2.8 `application_events` (Immutable Audit Trail)
```sql
CREATE TABLE application_events (
    id TEXT PRIMARY KEY,
    application_id TEXT NOT NULL REFERENCES applications(id),
    event_type TEXT NOT NULL,          -- "JOB_DISCOVERED", "MATCH_CALCULATED", "RESUME_GENERATED", "HUMAN_APPROVAL", "SUBMISSION_COMPLETED"
    payload TEXT NOT NULL,             -- JSON string of event metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 3. Pydantic Model Contracts

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class MatchResultSchema(BaseModel):
    score: float = Field(ge=0, le=100, description="Overall match score")
    decision: str = Field(description="PRIORITY, HIGH, MEDIUM, REVIEW, or REJECT")
    matched_requirements: List[str]
    missing_requirements: List[str]
    hard_failures: List[str] = []
    rationale: str
    confidence: float = Field(ge=0, le=1.0)
```
