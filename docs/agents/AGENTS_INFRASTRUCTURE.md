# Antigravity Agents Infrastructure Specification

This document details the multi-agent infrastructure, team roles, collaboration protocols, and agent boundaries for developing and operating **JobPilot** using Google Antigravity 2.0.

---

## 1. Overview & Architectural Rationale

Rather than relying on a single monolithic LLM agent to handle the entire codebase, JobPilot uses **7 specialized parallel agents**. Each agent operates within a dedicated domain, enforcing strict separation of concerns, higher code quality, and token efficiency.

```
                                  ┌───────────────────────────┐
                                  │   @jobpilot-architect     │
                                  │   (System Specs & DB)     │
                                  └─────────────┬─────────────┘
                                                │
         ┌──────────────────────────────────────┼──────────────────────────────────────┐
         ▼                                      ▼                                      ▼
┌──────────────────┐                  ┌──────────────────┐                  ┌──────────────────┐
│ @jobpilot-backend│                  │   @jobpilot-ai   │                  │@jobpilot-browser │
│ (FastAPI & Core) │                  │ (Matching & Facts│                  │ (Adapters & Auto)│
└────────┬─────────┘                  └────────┬─────────┘                  └────────┬─────────┘
         │                                      │                                      │
         └──────────────────────────────────────┼──────────────────────────────────────┘
                                                │
         ┌──────────────────────────────────────┴──────────────────────────────────────┐
         ▼                                                                             ▼
┌──────────────────┐                                                            ┌──────────────────┐
│@jobpilot-frontend│                                                            │ @jobpilot-qa &   │
│ (Next.js & UI)   │                                                            │@jobpilot-security│
└──────────────────┘                                                            └──────────────────┘
```

---

## 2. Specialized Agent Profiles

### 2.1 `@jobpilot-architect`
- **Role**: System Architect & Technical Lead.
- **Responsibilities**:
  - Owns system data schemas, API contracts, system ADRs (Architecture Decision Records), and monorepo structure.
  - Maintains `ARCHITECTURE.md`, `DATA_MODELS.md`, and `AGENTS.md`.
  - Audits PRs and interface boundary changes to ensure zero breaking changes across components.
- **Permitted Tools**: `view_file`, `write_to_file`, `replace_file_content`, `grep_search`, `list_dir`.
- **Primary Directory Scope**: `packages/core/types`, `docs/`, `AGENTS.md`, `ARCHITECTURE.md`.

### 2.2 `@jobpilot-backend`
- **Role**: Backend & Core Systems Engineer.
- **Responsibilities**:
  - Implements FastAPI server endpoints (`apps/api`).
  - Implements database models, migration scripts, and repository access layers (`packages/core`).
  - Implements job normalizer, deduplication engine, and background scheduler worker (`apps/worker`).
- **Permitted Tools**: Python execution, `pytest`, database migration tools, file editing tools.
- **Primary Directory Scope**: `apps/api/`, `apps/worker/`, `packages/core/`, `packages/validation/`.

### 2.3 `@jobpilot-ai`
- **Role**: AI / LLM Intelligence Engineer.
- **Responsibilities**:
  - Implements Candidate $\leftrightarrow$ JD multi-dimensional match engine (`packages/matching`).
  - Manages prompt engineering & prompt versioning (`packages/matching/prompts`).
  - Implements the **Resume Engine** and **Resume Integrity Guard** (`packages/resume`).
  - Enforces structured JSON output parsers and verified-fact constraints.
- **Permitted Tools**: Python execution, LLM API test runners, file editing tools.
- **Primary Directory Scope**: `packages/matching/`, `packages/resume/`, `data/fixtures/`.

### 2.4 `@jobpilot-browser`
- **Role**: Browser Automation & Source Policy Engineer.
- **Responsibilities**:
  - Implements Playwright browser helpers (`packages/applications`).
  - Implements source policies and platform adapters (`packages/sources`).
  - Manages `HumanTask` triggers for CAPTCHA, OTP, and mandatory human reviews.
  - Ensures compliance with platform policies (e.g. human-assisted mode for LinkedIn).
- **Permitted Tools**: Playwright browser subagent, Python execution, file editing tools.
- **Primary Directory Scope**: `packages/sources/`, `packages/applications/`.

### 2.5 `@jobpilot-frontend`
- **Role**: Frontend & UI/UX Engineer.
- **Responsibilities**:
  - Implements Next.js web application (`apps/web`).
  - Creates candidate profile management, discovery job feed, match inspection modal, resume reviewer, and human intervention dashboard.
  - Connects UI components to FastAPI backend endpoints.
- **Permitted Tools**: Node.js/npm commands, Next.js build verification, file editing tools.
- **Primary Directory Scope**: `apps/web/`.

### 2.6 `@jobpilot-qa`
- **Role**: QA & Testing Engineer.
- **Responsibilities**:
  - Manages the **100-JD Golden Dataset** benchmark (`data/fixtures/jobs`).
  - Writes and executes unit, integration, and E2E pipeline tests (`tests/`).
  - Runs regression suites on LLM match score drift and resume integrity accuracy.
- **Permitted Tools**: `pytest`, test runner scripts, file editing tools.
- **Primary Directory Scope**: `tests/`, `data/fixtures/`, `scripts/`.

### 2.7 `@jobpilot-security`
- **Role**: Security & Privacy Officer.
- **Responsibilities**:
  - Implements PII scrubbing before third-party LLM model invocations.
  - Audits session cookie storage, credential encryption, and redacted logging.
  - Maintains `SECURITY.md` and security scanning scripts.
- **Permitted Tools**: Code audit tools, grep search, file editing tools.
- **Primary Directory Scope**: `packages/core/security`, `SECURITY.md`.

---

## 3. Collaboration & Communication Protocols

1. **Contract-First Development**:
   - Before `@jobpilot-backend` or `@jobpilot-ai` write code, `@jobpilot-architect` defines Pydantic / TypeScript contracts.
2. **Worktree / Branch Isolation**:
   - Each agent works in clean git branches / sub-tasks to avoid write contention.
3. **Automated Verification Gate**:
   - Every agent task ends with running `pytest` or `npm run build`. No task is declared complete without clean output.
4. **Human Gateway**:
   - Destructive actions, real submission execution, or policy changes require human approval.
