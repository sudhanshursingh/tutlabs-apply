# JobPilot Development Roadmap (Phase 0 to Phase 11)

This document outlines the step-by-step development roadmap for **JobPilot**. Development proceeds sequentially, ensuring core intelligence and verification logic are solid before enabling automated browser execution.

---

## Roadmap Overview

```
Phase 0: Foundation ──► Phase 1: Candidate Intelligence ──► Phase 2: Job Engine
                                                                  │
Phase 5: Resume Engine ◄── Phase 4: Match Engine ◄── Phase 3: Job Validation
        │
        ▼
Phase 6: Application Planner ──► Phase 7: First Source Adapter ──► Phase 8: E2E Dry Run
                                                                         │
Phase 11: Multi-Source & Loop ◄── Phase 10: Analytics ◄── Phase 9: Controlled Production
```

---

## Detailed Phase Breakdown

### Phase 0: Foundation & Environment Setup
- **Goal**: Initialize project monorepo, environment configuration, database ORM setup, and core agent constitution.
- **Deliverables**:
  - Python virtual environment & package requirements (`fastapi`, `playwright`, `pydantic`, `pymupdf`, `pytest`).
  - Next.js TypeScript project structure (`apps/web`).
  - FastAPI server setup (`apps/api`).
  - SQLite / Supabase database migration scripts.
  - Initial `AGENTS.md` and repository documentation.
- **Acceptance Criteria**: `pytest` passes cleanly, Next.js builds with 0 errors, FastAPI server starts, database migrations execute.

---

### Phase 1: Candidate Intelligence & Verified Fact System
- **Goal**: Build candidate profile management and the zero-hallucination fact verification engine.
- **Deliverables**:
  - `CandidateProfile` and `CandidateFact` database models.
  - Fact import parser from raw resume / candidate text.
  - Manual & programmatic fact verification (`verified == true`).
- **Acceptance Criteria**: Master resume parsed into structured facts; unverified claims flagged; fact retrieval API functioning.

---

### Phase 2: Job Data Engine & Deduplication
- **Goal**: Implement job schema, source snapshots, normalization, and cross-source deduplication.
- **Deliverables**:
  - `Job`, `JobSource`, `JobSnapshot` schemas.
  - Job normalizer converting raw feeds into standard JSON structure.
  - Deduplicator identifying identical postings across channels (title, company, location, experience).
- **Acceptance Criteria**: 100 fixture jobs normalized with $\ge 95\%$ duplicate identification accuracy.

---

### Phase 3: Job Validation & Scam Detection
- **Goal**: Filter out fake jobs, expired listings, suspicious recruiters, and unrealistic compensation offers.
- **Deliverables**:
  - `CompanyValidator` (domain matching, web presence check).
  - `FreshnessCalculator` ($0-24\text{h} = 100$, $1-3\text{d} = 90$, $4-7\text{d} = 75$, $8-14\text{d} = 50$, $15-30\text{d} = 20$, $30+\text{d} = 0$).
  - `FraudDetector` (signals: payment request, registration fee, Gmail recruiter, salary anomaly).
- **Acceptance Criteria**: Correctly flags seeded fake/expired/scam test postings in fixtures.

---

### Phase 4: Multi-Dimensional Matching Engine
- **Goal**: Score Candidate $\leftrightarrow$ JD compatibility using deterministic rules + LLM analysis.
- **Deliverables**:
  - Hard Rejection Rules (experience gap, salary floor, missing mandatory certifications, location incompatibility).
  - Multi-dimensional scoring formula:
    $$\text{Match Score} = 0.30(\text{Skill}) + 0.20(\text{Exp}) + 0.15(\text{Role}) + 0.10(\text{Domain}) + 0.10(\text{Loc}) + 0.10(\text{Comp}) + 0.05(\text{Seniority})$$
  - Structured JSON response contract (`score`, `decision`, `matched_requirements`, `missing_requirements`, `rationale`).
  - 100-JD Golden Dataset benchmark suite.
- **Acceptance Criteria**: Known good match jobs score $>85$; known bad match jobs score $<60$.

---

### Phase 5: Resume Engine & Integrity Guard
- **Goal**: Generate job-tailored ATS-friendly PDF resumes strictly backed by verified candidate facts.
- **Deliverables**:
  - Master resume variant selector (`java_backend`, `sdet`, `fullstack`, `banking`).
  - LLM resume tailoring prompt with keyword alignment.
  - `ResumeIntegrityGuard`: validates every claim against `candidate_facts`.
  - PyMuPDF PDF builder generating clean ATS layout.
- **Acceptance Criteria**: Integrity guard returns `PASS` for valid resumes; flags `FAIL` and blocks application if unverified claim is detected.

---

### Phase 6: Application Planner & Human Gateway
- **Goal**: Create application execution plans and human intervention workflow.
- **Deliverables**:
  - `ApplicationPlan` & `SourcePolicy` configuration.
  - `HumanTask` queue & notification handler (LOGIN, CAPTCHA, OTP, REVIEW, SCREENING_QUESTION, SUBMIT).
  - `ApplicationStateMachine` (CREATED $\rightarrow$ PREPARING $\rightarrow$ READY_FOR_REVIEW $\rightarrow$ HUMAN_REVIEW $\rightarrow$ EXECUTING $\rightarrow$ SUBMITTED $\rightarrow$ VERIFIED).
- **Acceptance Criteria**: Correctly routes jobs to Permitted Automation vs Human-Assisted flows based on source policy.

---

### Phase 7: First Source Adapter (Direct ATS)
- **Goal**: Implement first operational adapter targeting direct employer ATS feeds / public career portals.
- **Deliverables**:
  - Base `JobSourceAdapter` interface (`discover`, `normalize`, `validate`, `prepare_application`, `execute`, `verify`).
  - `DirectATSAdapter` for direct company career pages.
- **Acceptance Criteria**: Successful job discovery, pre-filling, and mock submission verification on sample ATS forms.

---

### Phase 8: End-to-End Dry Run Pipeline
- **Goal**: Execute 100 jobs through full pipeline ending strictly at Human Review stop (0 actual network submissions).
- **Deliverables**:
  - Dry run orchestration script (`scripts/e2e_dry_run.py`).
  - Pipeline inspection report generator.
- **Acceptance Criteria**: All 100 jobs processed; qualified jobs produce tailored resumes & prepared application plans; human tasks queued properly.

---

### Phase 9: Controlled Production Rollout
- **Goal**: Gradually launch real application submissions with strict rate limits.
- **Deliverables**:
  - Daily submission rate limiter (5 applications/day $\rightarrow$ 10/day $\rightarrow$ 20/day).
  - Submission verification check (confirmation page detection, application ID capture, email confirmation).
- **Acceptance Criteria**: $100\%$ submission verification accuracy; zero unapproved applications submitted.

---

### Phase 10: Analytics Subsystem
- **Goal**: Track performance metrics across the application funnel.
- **Deliverables**:
  - Funnel metrics dashboard (Applications $\rightarrow$ Responses $\rightarrow$ Interviews $\rightarrow$ Offers).
  - Performance breakdown by source, role, company type, and resume variant.
- **Acceptance Criteria**: Dashboard displays real-time interview conversion rate and source effectiveness metrics.

---

### Phase 11: Multi-Source Expansion & Learning Loop
- **Goal**: Add remaining source adapters and enable feedback-based prioritization.
- **Deliverables**:
  - Naukri permitted adapter & LinkedIn human-assisted adapter.
  - Learning Loop: adjusts match weightings and role prioritization based on interview response feedback.
- **Acceptance Criteria**: System automatically prioritizes role types that yield higher interview conversion rates.
