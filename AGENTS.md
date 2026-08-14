# JobPilot Agent Constitution (`AGENTS.md`)

Welcome to **JobPilot**, an AI-powered personal Job Acquisition & Application Automation Engine. This file defines the core principles, constraints, non-goals, and operational instructions for all Google Antigravity agents working on this repository.

---

## 1. Core Principles

1. **Accuracy > Volume**: 100 high-quality, legitimate, tailored applications are infinitely better than 1,000 spam applications.
2. **Verified Facts Only**: 
   - AI may rephrase facts for keyword alignment.
   - AI **MUST NEVER** invent, hallucinate, or fabricate candidate facts (skills, experience years, metrics, company names, degrees, certifications).
   - All resume and application tailoring must pull exclusively from `candidate_facts` where `verified == true`.
3. **Source-Aware Automation**:
   - Every job platform has a strict, configurable execution policy (`SourcePolicy`).
   - Direct ATS feeds / permitted APIs may use **Permitted Automation Mode**.
   - Platforms with terms prohibiting third-party automated application/scraping (e.g. LinkedIn, Indeed) **MUST** operate in **Human-Assisted Mode**.
4. **Human-in-the-Loop by Design**: Human intervention is a feature, not a limitation. High-risk actions, final submissions, screening questions, and CAPTCHA/OTP steps pause for human approval.
5. **Everything is Observable**: Every decision, match score, rejection, and application step must be backed by transparent, structured rationale and immutable event logging.
6. **Reproducibility**: Given the same candidate profile, JD, and scoring configuration, the matching engine must produce deterministic, consistent evaluation scores.

---

## 2. Explicit Non-Goals & Forbidden Actions

Under no circumstances shall any code, prompt, or agent attempt to perform the following:

- ❌ **CAPTCHA solving or bypass** (Pause for human user).
- ❌ **MFA / OTP interception** (Request human intervention).
- ❌ **Credential theft or unencrypted credential storage**.
- ❌ **Bypassing platform access controls or rate limits**.
- ❌ **Fabricating candidate profiles, skills, or employment history**.
- ❌ **Automated recruiter spamming or unsolicited mass LinkedIn messaging**.
- ❌ **Evading bot detection mechanisms or using account rotation tricks**.
- ❌ **Submitting job applications without explicit candidate authorization**.
- ❌ **Applying to unsuitable/irrelevant jobs merely to inflate volume**.
- ❌ **Fabricating answers to screening questions**.

---

## 3. Antigravity Agent Roles & Architecture

JobPilot uses 7 specialized, parallel Antigravity agents:

| Agent Identifier | Focus Area | Responsibilities & Scope |
| :--- | :--- | :--- |
| `@jobpilot-architect` | **Architecture & Specs** | Owns database schemas, API specs, data models, ADRs, and folder structure consistency (`packages/core/types`, `docs/`). |
| `@jobpilot-backend` | **FastAPI & Worker** | Implements FastAPI services, SQLite/Supabase DB repositories, deduplication, normalizers, and application state machines (`apps/api`, `apps/worker`, `packages/core`). |
| `@jobpilot-ai` | **AI & Matching Engine** | Implements multi-dimensional JD match scoring, prompt versioning, structured JSON outputs, resume tailoring, and resume fact integrity guard (`packages/matching`, `packages/resume`). |
| `@jobpilot-browser` | **Browser & Adapters** | Implements Playwright browser helpers, source policy engine, source adapters (Direct ATS, Naukri, LinkedIn human-assisted), and human task triggers (`packages/sources`, `packages/applications`). |
| `@jobpilot-frontend` | **Next.js & Dashboard** | Implements candidate profile management, discovery feed, match rationale inspector, resume review UI, and human intervention portal (`apps/web`). |
| `@jobpilot-qa` | **QA & Testing** | Manages the 100-JD Golden Dataset benchmark, pytest suite, LLM match evaluation scripts, and E2E pipeline verification (`tests/`, `data/fixtures`). |
| `@jobpilot-security` | **Security & Privacy** | Implements PII scrubbing, secret management, session data protection, and redacted audit logging (`SECURITY.md`, middleware). |

---

## 4. Coding & Implementation Guidelines

- **Type Safety**: Python backend code must use strict Pydantic models and type hints. Frontend code must use strict TypeScript interfaces.
- **Structured LLM Outputs**: All LLM model calls must produce validated JSON Schema outputs (e.g. via Pydantic output parsers). Plain text responses like *"This looks like a great job!"* are prohibited as API contracts.
- **Error Handling**: Never mask runtime errors, swallow exceptions, or return dummy 0-byte fallbacks. Inspect full tracebacks and fix underlying contract issues.
- **Testing**: Write unit tests for all core scoring, deduplication, validation, and integrity algorithms before declaring features complete.
- **PII Scrubbing**: Scrub phone numbers, personal email, and street address prior to sending candidate data to third-party LLM providers for matching. PII is attached only at final resume PDF rendering.
