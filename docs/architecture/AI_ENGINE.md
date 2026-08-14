# JobPilot AI & Intelligence Engine Specification

This document details the multi-dimensional Candidate-JD Match Engine, Resume Integrity Guard, Prompt Versioning System, AI Privacy Layer, and Cost Optimization Pipeline for **JobPilot**.

---

## 1. Multi-Dimensional Candidate $\leftrightarrow$ JD Match Engine

### 1.1 Match Score Formula

Matching is evaluated across 7 weighted dimensions:

$$\text{Match Score} = 0.30(\text{Skill}) + 0.20(\text{Exp}) + 0.15(\text{Role}) + 0.10(\text{Domain}) + 0.10(\text{Loc}) + 0.10(\text{Comp}) + 0.05(\text{Seniority})$$

| Dimension | Weight | Evaluation Criteria |
| :--- | :--- | :--- |
| **Skill Match** | $30\%$ | Overlap of candidate verified skills vs mandatory/optional JD technical skills. |
| **Experience Match** | $20\%$ | Total relevant months of experience vs JD min/max requirements. |
| **Role Match** | $15\%$ | Title and primary job function alignment (e.g. Java Backend vs SDET). |
| **Domain Match** | $10\%$ | Industry domain experience (e.g. Banking, Fintech, SaaS, E-commerce). |
| **Location Match** | $10\%$ | Candidate location preferences vs job location & remote status. |
| **Compensation Match**| $10\%$ | Target candidate salary band vs JD salary budget. |
| **Seniority Match** | $5\%$ | Individual contributor vs lead/manager expectations. |

### 1.2 Match Categories & Thresholds
- **$90 - 100$**: `PRIORITY` (Auto-qualify for application preparation).
- **$80 - 89$**: `HIGH` (Qualified for application preparation).
- **$70 - 79$**: `MEDIUM` (Requires manual candidate review).
- **$60 - 69$**: `REVIEW` (Low match, review required).
- **$< 60$**: `REJECT` (Automatic archive).

### 1.3 Hard Rejection Rules
Hard rules execute deterministically **before** invoking LLMs to save cost and enforce strict boundaries:
- `IF minimum_experience > candidate_experience + tolerance -> REJECT`
- `IF salary_max < candidate_min_salary -> REJECT`
- `IF mandatory_certification_lacking -> REJECT`
- `IF location_impossible AND role_not_remote -> REJECT`

---

## 2. Resume Integrity Guard

The **Resume Integrity Guard** ensures zero AI hallucinations in generated resumes.

```
Candidate Profile + Master Resume
              │
              ▼
   Verified Fact Store (`verified == true`)
              │
              ▼
   LLM Resume Tailoring Engine
              │
              ▼
    Resume Integrity Guard
  ┌───────────────────────────┐
  │ Verification Checklist:   │
  │ ✓ Every skill verified    │
  │ ✓ Every company verified  │
  │ ✓ Dates match profile     │
  │ ✓ Degrees match profile   │
  │ ✓ Metrics sourced         │
  └─────────────┬─────────────┘
                │
        ┌───────┴───────┐
        ▼               ▼
     [PASS]          [FAIL]
        │               │
  Compile PDF      Block Application & Log Alert
```

---

## 3. Structured Prompt Versioning System

All LLM prompts are stored in version-controlled packages under `packages/matching/prompts/`:
- `match_v1.py` / `match_v2.py`
- `resume_tailor_v1.py`
- `fraud_detector_v1.py`
- `screening_answer_v1.py`

Every execution records model metadata: `prompt_version`, `model_name`, `input_hash`, `output_json`, `latency_ms`, `token_usage`, and `score`.

---

## 4. AI Cost Optimization Pipeline

To minimize LLM API cost, jobs pass through a multi-stage filtering funnel:

```
500 Discovered Job Postings
           │
           ▼
[Deterministic Rules Filter] ──► 200 Hard Rejected
           │
           ▼ 300 Jobs
[Cheap / Fast LLM Model (e.g. Gemini Flash)] ──► 150 Low Match Filtered
           │
           ▼ 150 Jobs
[Strong LLM Model (Deep Analysis)] ──► 50 Qualified Applications Prepared
```

---

## 5. AI Privacy & PII Scrubbing Layer

Before job descriptions and candidate profiles are sent to external LLMs:
- Phone numbers, email addresses, and home street addresses are **scrubbed**.
- Candidate details are sent as anonymized technical facts.
- Contact PII is attached **only** at final local PDF rendering.
