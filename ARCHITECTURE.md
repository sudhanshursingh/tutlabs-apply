# JobPilot System Architecture

This document describes the end-to-end technical architecture, component breakdown, technology stack, and repository organization for **JobPilot** — an AI-powered personal Job Acquisition & Application Automation Engine.

---

## 1. High-Level Architecture & Pipeline

JobPilot separates the **Core Intelligence** (always reusable candidate facts, matching engine, resume tailoring, fraud detection, analytics) from **Platform Execution** (source-aware policy adapters).

```
┌─────────────────────┐
│ Candidate Profile   │
└──────────┬──────────┘
           │
           ▼
┌─────────────┐        ┌─────────────────────┐
│ Job Sources │───────►│ Discovery Layer     │
└─────────────┘        └──────────┬──────────┘
                                  │
                                  ▼
                        ┌──────────────────┐
                        │ Normalizer       │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Deduplication    │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Job Validator    │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Match Engine     │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Fraud Detector   │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Ranking Engine   │
                        └────────┬─────────┘
                                 │
                   ┌─────────────┴─────────────┐
                   ▼                           ▼
            Reject / Archive             Qualified
                                               │
                                               ▼
                                     ┌─────────────────┐
                                     │ Resume Engine   │
                                     └────────┬────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │ Application     │
                                     │ Planner         │
                                     └────────┬────────┘
                                              │
                                 ┌────────────┴───────────┐
                                 ▼                        ▼
                        Permitted automation       Human approval
                                 │                        │
                                 └────────────┬───────────┘
                                              ▼
                                     ┌─────────────────┐
                                     │ Submission      │
                                     └────────┬────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │ Verification    │
                                     └────────┬────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │ Application DB  │
                                     └────────┬────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │ Analytics       │
                                     └────────┬────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │ Learning Loop   │
                                     └─────────────────┘
```

---

## 2. Technology Stack

| Layer | Component | Choice | Rationale |
| :--- | :--- | :--- | :--- |
| **Backend API** | Python / FastAPI | FastAPI | Async performance, native Pydantic validation, Python AI ecosystem integration. |
| **Browser Engine**| Python / Playwright | Playwright | Robust browser automation, headless execution, human-assisted step pause. |
| **Database** | SQLite (MVP) / Supabase (Prod) | SQLite / PostgreSQL | Zero-config local MVP transitioning cleanly to PostgreSQL/Supabase. |
| **Frontend** | Next.js / TypeScript | Next.js + Tailwind CSS | Rich UI dashboard, SSR/SSG, modern UI component state management. |
| **AI / LLM** | Provider Abstraction | Gemini / OpenAI / Anthropic | Unified `LLMProvider` interface to avoid single-vendor lock-in. |
| **PDF Processing**| Python Libraries | PyMuPDF, python-docx | High-fidelity ATS-friendly PDF resume rendering and validation. |
| **Scheduling** | Async Worker / APScheduler | Python APScheduler | Background discovery runs, job freshness verification, scheduled notifications. |

---

## 3. Monorepo Repository Structure

```
jobpilot/
├── AGENTS.md                 # Antigravity agent constitution & rules
├── README.md                 # Project introduction & setup guide
├── dev.md                    # Original master PRD blueprint
├── ARCHITECTURE.md           # System architecture overview
├── ROADMAP.md                # Phase 0 to Phase 11 phase breakdown
│
├── apps/
│   ├── api/                  # FastAPI backend server
│   ├── worker/               # Background task scheduler & job discovery worker
│   └── web/                  # Next.js web dashboard
│
├── packages/
│   ├── core/                 # Core data models, schemas, DB repositories
│   ├── matching/             # Candidate-JD match engine & prompts
│   ├── resume/               # Resume tailoring & integrity guard
│   ├── validation/           # Job freshness, company verification, scam detector
│   ├── applications/         # Application planner & state machine
│   ├── sources/              # Source adapter interfaces & platform policies
│   └── notifications/        # Telegram, desktop, email alerting handlers
│
├── data/
│   ├── fixtures/             # 100-JD Golden Dataset benchmark
│   └── samples/              # Sample candidate profiles & master resumes
│
├── tests/
│   ├── unit/                 # Pytest unit test suites
│   ├── integration/          # DB & API integration tests
│   ├── e2e/                  # End-to-end dry-run pipeline tests
│   └── fixtures/             # Test fixtures & mocks
│
├── scripts/                  # Helper CLI scripts & bench tools
├── docs/                     # Detailed architectural spec docs
│   ├── agents/               # AGENTS_INFRASTRUCTURE.md
│   └── architecture/         # DATA_MODELS.md, SOURCE_POLICIES.md, AI_ENGINE.md
│
└── infra/                    # Docker, migration scripts, env configs
```

---

## 4. Key Architectural Subsystems

### 4.1 Intelligence vs. Execution Separation
Platform adapters (e.g. `WorkdayAdapter`, `NaukriAdapter`, `LinkedInAdapter`) implement a common interface (`discover()`, `normalize()`, `validate()`, `prepare_application()`, `execute()`, `verify()`). If a platform terms or HTML layout changes, only its adapter is modified; the core candidate facts, matching engine, resume tailor, and analytics remain untouched.

### 4.2 Verified Fact System
The resume engine strictly reads from a verified fact table (`candidate_facts`). AI generation is prohibited from outputting facts where `verified == false`. Before PDF compilation, a `ResumeIntegrityGuard` cross-verifies every claim in the generated resume against the candidate fact store.

### 4.3 Human Intervention Gateway
When an application plan requires human steps (e.g. CAPTCHA, OTP, salary confirmation, final submission preview), the system generates a `HumanTask` entry, notifies the user via desktop/Telegram notification, and provides a direct link/modal in the Next.js UI to complete or approve the action.

### 4.4 Immutable Event Log
Every state transition (`JOB_DISCOVERED`, `JOB_NORMALIZED`, `MATCH_CALCULATED`, `RESUME_GENERATED`, `APPLICATION_SUBMITTED`) records an immutable event in `application_events`. This ensures complete auditability and observable decision trails.
