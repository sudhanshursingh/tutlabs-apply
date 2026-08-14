PRD: AI Job Acquisition & Application Automation Engine

Project codename: JobPilot
Document version: 1.0
Status: Development Blueprint
Primary developer: You + Google Antigravity agents
Target outcome: A production-grade personal job acquisition engine that discovers, validates, ranks, tailors, prepares, and submits high-quality job applications through permitted/official mechanisms, with human approval wherever platform rules or application complexity require it.

I researched the current Antigravity capabilities and the relevant platform constraints before structuring this. Antigravity 2.0 is now positioned as a standalone agent command center with asynchronous agents, scheduled tasks, browser interaction, MCP/skills, worktrees and artifacts. Its IDE also supports browser agents and parallel agents. 

One important architectural correction from our earlier discussion: we should not make “scrape LinkedIn + autonomously submit applications” a core requirement. LinkedIn explicitly prohibits third-party software that scrapes or automates activity, and Indeed similarly prohibits automated job applications except through its expressly permitted tooling. 

So we're going to build something considerably smarter: the engine owns the intelligence and workflow, while each source has a configurable execution policy. That means we can fully automate channels where the platform explicitly permits it, use official APIs/integrations where available, and stop for a human action where required. No CAPTCHA-bypass circus.


---

1. Executive Summary

1.1 Problem

Job searching currently requires repeatedly performing:

Search
→ Open JD
→ Determine relevance
→ Check company
→ Check experience
→ Compare skills
→ Check salary/location
→ Modify resume
→ Answer questions
→ Apply
→ Record application
→ Track status

Doing this manually across multiple sources is slow and inconsistent.

The proposed system turns that into:

Job Sources
     ↓
Discovery
     ↓
Normalization
     ↓
Deduplication
     ↓
Job Validation
     ↓
Candidate ↔ JD Matching
     ↓
Fraud / Scam Detection
     ↓
Priority Ranking
     ↓
Resume Strategy
     ↓
Application Preparation
     ↓
Permitted Submission / Human Approval
     ↓
Verification
     ↓
Tracking
     ↓
Analytics
     ↓
Learning


---

2. Product Vision

The product is not an auto-apply bot.

It is an:

> AI Job Acquisition Engine that continuously finds legitimate, relevant opportunities and minimizes the human work required to submit high-quality applications.



The end state should feel like having a small recruiting operations team working for one candidate.

Human:

10-20 minutes/day

System:

Discovery
Validation
Scoring
Tailoring
Preparation
Tracking
Analytics


---

3. Target User

Primary user

You.

Candidate profile

The initial profile should be configurable rather than hardcoded.

Initial target profile:

Experience:
~2 years

Primary targets:
Java Developer
Backend Developer
Software Engineer
SDET
Automation Engineer

Secondary:
Full Stack Developer
Solutions Engineer
Software Engineer - Banking

Target compensation:
₹12L+ preferably
₹12-14L target band

Preferred:
Product companies
Fintech
Banking
SaaS
AI startups
Large technology companies

Locations:
Mumbai
Pune
Bangalore
Hyderabad
Delhi NCR
Remote
International opportunities where eligible

The system must never assume this profile permanently.

Everything should live in configuration.


---

4. Goals

P0 Goals

G1. Centralized job discovery

Collect opportunities from multiple permitted sources.

G2. Job normalization

Convert different job formats into one standard schema.

G3. Duplicate detection

Identify the same vacancy appearing across:

LinkedIn
Naukri
Indeed
Foundit
Company website
ATS

G4. Job legitimacy validation

Detect:

expired jobs

duplicate jobs

suspicious recruiters

fake jobs

missing company presence

unrealistic compensation

payment requests

suspicious contact information

recruiter impersonation

job aggregators pretending to be employers


Naukri itself advises jobseekers to verify employers and flags payment requests, requests for financial information, lack of company web presence, and “too good to be true” offers as red flags. 

G5. Candidate-job matching

Generate a reliable match score.

G6. Resume tailoring

Generate a job-specific resume only from verified candidate facts.

G7. Application preparation

Pre-fill permitted application information.

G8. Application execution

Use:

Official API
OR
official integration
OR
supported platform mechanism
OR
human-in-the-loop browser interaction

depending on source policy.

G9. Application tracking

Every application becomes a persistent record.

G10. Analytics

Measure:

applications → responses → interviews → offers

not merely application volume.


---

5. Non-Goals

The following are explicitly out of scope:

❌ CAPTCHA solving/bypass

❌ MFA/OTP interception

❌ Credential theft

❌ bypassing platform access controls

❌ fake profiles

❌ fake experience

❌ fake skills

❌ automated recruiter spam

❌ mass LinkedIn messaging

❌ evading bot detection

❌ account rotation to defeat restrictions

❌ submitting applications without candidate authorization

❌ applying to obviously unsuitable jobs merely to increase volume

❌ fabricating answers to screening questions

This isn't because the software couldn't be made to do increasingly questionable things. It is because building a useful career system is more intelligent than building a digital version of a guy repeatedly kicking a website's front door.


---

6. Product Principles

P1. Accuracy > Volume

100 excellent applications > 1,000 junk applications.

P2. Verified facts only

AI may rephrase facts.

AI may not create facts.

P3. Source-aware automation

Each job source has its own execution policy.

SOURCE
  ↓
Policy
  ↓
Allowed automation

P4. Human-in-the-loop by design

Human intervention is a feature, not a failure.

P5. Everything is observable

Every decision needs an explanation.

Example:

Why was this job rejected?

Score: 51

Reasons:
- Required 5+ years
- Required AWS production experience
- Salary below target

P6. Reproducibility

Given the same:

candidate profile
+
JD
+
scoring configuration

the system should produce approximately the same result.


---

7. High-Level Architecture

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
                                               ▼
                                      ┌─────────────────┐
                                      │ Verification    │
                                      └────────┬────────┘
                                               ▼
                                      ┌─────────────────┐
                                      │ Application DB  │
                                      └────────┬────────┘
                                               ▼
                                      ┌─────────────────┐
                                      │ Analytics       │
                                      └─────────────────┘


---

8. Recommended Technology Stack

Given your existing skills, don't introduce 19 exotic technologies merely because GitHub has been bored lately.

Backend

Python

Why:

Playwright

scraping/parsing where permitted

AI SDKs

document processing

automation

data processing


Browser

Playwright

Use for:

browser automation where permitted

testing

human-assisted flows

supported application interactions


API

FastAPI

Database

MVP

SQLite

Production

Supabase PostgreSQL

You already know Supabase, so there's no reason to learn another database ecosystem while building the actual product.

Frontend

Next.js + TypeScript + Tailwind

Again, your existing stack.

AI

Provider abstraction:

LLMProvider
├── Gemini
├── OpenAI
├── Anthropic
└── Local model

Don't tightly couple the system to one model.

PDF

Python:

PyMuPDF
pdfplumber
python-docx

Scheduling

Initial:

APScheduler / cron

Later:

Supabase scheduled functions
or
Cloud scheduler

Antigravity 2.0 itself also supports scheduled tasks and asynchronous agent workflows, which makes it useful for development/maintenance workflows. 


---

9. Repository Structure

jobpilot/
│
├── AGENTS.md
│
├── README.md
├── PRD.md
├── ARCHITECTURE.md
├── SECURITY.md
├── CONTRIBUTING.md
│
├── apps/
│   ├── api/
│   ├── worker/
│   └── web/
│
├── packages/
│   ├── core/
│   ├── matching/
│   ├── resume/
│   ├── validation/
│   ├── applications/
│   ├── sources/
│   └── notifications/
│
├── data/
│   ├── fixtures/
│   └── samples/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── fixtures/
│
├── scripts/
│
├── docs/
│   ├── architecture/
│   ├── decisions/
│   ├── source-policies/
│   └── runbooks/
│
└── infra/


---

10. Candidate Profile Engine

Create:

candidate_profile

Fields:

identity
contact
location
experience
education
skills
technologies
domain_experience
projects
achievements
certifications
salary_preferences
location_preferences
role_preferences
company_preferences
availability
work_authorization


---

11. Verified Fact System

This is one of the most important components.

Every resume fact should have:

fact_id
category
value
source
verified
confidence
allowed_to_use

Example:

FACT-001
category: skill
value: Java
verified: true
source: candidate_resume

Another:

FACT-023
category: achievement
value: "Handled 20+ production releases"
verified: true
source: candidate_input

LLM generation must only consume:

verified == true


---

12. Job Data Model

Job
├── id
├── source
├── source_job_id
├── source_url
├── title
├── company
├── company_domain
├── location
├── remote_type
├── experience_min
├── experience_max
├── salary_min
├── salary_max
├── description
├── skills
├── employment_type
├── posted_at
├── deadline
├── discovered_at
├── last_verified_at
├── status
└── validation


---

13. Job Lifecycle

DISCOVERED
     ↓
NORMALIZED
     ↓
DEDUPLICATED
     ↓
VALIDATING
     ↓
VALID
     ↓
MATCHED
     ↓
QUALIFIED
     ↓
APPLICATION_READY
     ↓
APPROVAL_REQUIRED
     ↓
SUBMITTED
     ↓
VERIFIED
     ↓
TRACKING

Failure branches:

INVALID
DUPLICATE
EXPIRED
SCAM_SUSPECTED
LOW_MATCH
BLOCKED
NEEDS_HUMAN
FAILED


---

14. Job Validation Engine

A job is not considered “good” merely because it contains the words Java and Developer.

Create validation categories.

14.1 Company verification

Check:

Company website
Company domain
Company LinkedIn presence where permitted
Known corporate domain
Job posting consistency

14.2 Job freshness

Calculate:

freshness_score

Example:

0-24 hours      = 100
1-3 days        = 90
4-7 days        = 75
8-14 days       = 50
15-30 days      = 20
30+ days        = 0

Configurable.

14.3 Scam signals

Examples:

payment required
registration fee
personal bank information
unusual Gmail recruiter
no company presence
guaranteed job
guaranteed salary
no interview

Naukri specifically highlights several of these as job-scam indicators. 


---

15. Candidate-JD Match Engine

Do not simply ask:

> “How well does this resume match this JD?”



Use multiple dimensions.

Match Score =
Skill Match       30%
Experience Match  20%
Role Match        15%
Domain Match      10%
Location          10%
Compensation      10%
Seniority          5%

Example:

Skill match:       89
Experience:        95
Role:              92
Domain:            81
Location:         100
Compensation:      75
Seniority:         90

Final:             89.1


---

16. Hard Rejection Rules

AI should not override hard rules.

Example:

IF minimum_experience > candidate_experience + tolerance
→ reject

IF salary_max < candidate_min_salary
→ reject

IF role explicitly requires mandatory certification candidate lacks
→ reject

IF location is impossible and role isn't remote
→ reject

This prevents the LLM from producing:

> “Although you don't have the required five years of experience, I believe you are an excellent fit.”



Thank you, robot, but HR's database does not award points for optimism.


---

17. Match Categories

90-100 → PRIORITY
80-89  → HIGH
70-79  → MEDIUM
60-69  → REVIEW
<60    → REJECT

For your first production run:

AUTO-QUALIFY >= 85

Not auto-submit.


---

18. Resume Engine

Create a Master Resume.

Then create variants:

master_resume
│
├── java_backend
├── sdet
├── fullstack
├── software_engineer
└── banking_technology

The engine selects the closest base.

Then tailors:

JD
 ↓
Required skills
 ↓
Relevant candidate facts
 ↓
Resume variant
 ↓
Keyword alignment
 ↓
Ordering
 ↓
Final resume


---

19. Resume Integrity Guard

Before generating the PDF, validate:

Every skill exists in candidate profile
Every employer exists
Every date matches
Every degree matches
Every project exists
Every achievement is sourced
No fabricated technology
No invented metrics

Output:

Resume Integrity: PASS

or:

Resume Integrity: FAILED

Reason:
Generated "AWS production experience"
Candidate profile: not verified

Application blocked.


---

20. Application Planner

The planner decides what happens next.

ApplicationPlan
├── job_id
├── source
├── method
├── resume
├── cover_letter
├── answers
├── required_fields
├── optional_fields
├── human_steps
├── risk
└── execution_policy

Example:

METHOD:
HUMAN_ASSISTED

Steps:
1. Open application
2. Pre-fill profile
3. Attach generated resume
4. Show screening questions
5. Generate answers
6. Human reviews
7. Human submits


---

21. Source Adapter Architecture

Never write:

if linkedin:
   ...
elif naukri:
   ...

throughout your codebase.

Instead:

JobSourceAdapter
│
├── NaukriAdapter
├── LinkedInAdapter
├── IndeedAdapter
├── WorkIndiaAdapter
├── FounditAdapter
├── CompanyCareerAdapter
└── ATSAdapter

Each adapter implements:

discover()
normalize()
validate()
get_application_method()
prepare_application()
execute()
verify()


---

22. Source Policy

Create a configuration:

source: linkedin

discovery:
  method: manual_import
  official_api: false

application:
  automation: prohibited
  mode: human_assisted

captcha:
  action: pause

otp:
  action: human

submission:
  requires_human: true

This allows the engine to evolve without rewriting the core.

For LinkedIn, this matters because its current agreement explicitly prohibits unauthorized automated access and scraping, and LinkedIn's help documentation explicitly says third-party crawlers, bots and automation are prohibited. 

Indeed is similarly explicit that automated systems, including AI/agentic AI, cannot access or submit applications without express permission, except permitted tooling. 


---

23. Human Intervention Engine

This should be a first-class subsystem.

HumanTask
├── id
├── application_id
├── task_type
├── instructions
├── screenshot
├── url
├── created_at
├── priority
└── status

Task types:

LOGIN
CAPTCHA
OTP
REVIEW
SCREENING_QUESTION
SALARY_CONFIRMATION
LEGAL_CONSENT
SUBMIT


---

24. Application State Machine

CREATED
 ↓
PREPARING
 ↓
READY_FOR_REVIEW
 ↓
HUMAN_REVIEW
 ↓
EXECUTING
 ↓
WAITING_FOR_USER
 ↓
SUBMITTED
 ↓
VERIFIED

Failure:

FAILED
RETRYABLE
BLOCKED
CANCELLED


---

25. Application Verification

Never trust the click.

After submission:

Did confirmation appear?
Did application ID appear?
Did URL change?
Did confirmation email arrive?
Does source show applied status?

Then:

submission_confidence

Example:

Application submitted
Confidence: 97%
Evidence:
✓ Confirmation page
✓ Application ID
✓ Timestamp


---

26. Database Schema

Core tables:

users
candidate_profiles
candidate_facts
resumes
resume_versions

jobs
job_sources
job_snapshots
job_validations
job_matches

applications
application_events
application_answers
application_documents

companies
company_validations

human_tasks
notifications

model_runs
audit_logs
system_errors


---

27. Application Table

applications

id
job_id
candidate_id
source
resume_id
match_score
validation_score
application_method
status
submitted_at
submission_confidence
external_application_id
created_at
updated_at


---

28. Event Log

Every important action creates an immutable event.

JOB_DISCOVERED
JOB_NORMALIZED
JOB_DUPLICATE
JOB_VALIDATED
MATCH_CALCULATED
RESUME_GENERATED
RESUME_VALIDATED
APPLICATION_CREATED
HUMAN_APPROVAL
SUBMISSION_STARTED
SUBMISSION_COMPLETED
SUBMISSION_FAILED
STATUS_CHANGED

This will save your sanity when debugging.


---

29. Dashboard

Main screen

JOBPILOT

Today's Pipeline

Discovered          382
Validated            211
High Match            46
Application Ready     31
Awaiting Review        8
Submitted             23

Interview Rate        7.8%


---

30. Job Feed

Each job card:

Java Backend Developer
ABC Technologies

Match: 91%
Validation: 96%
Freshness: 94%

₹12-18 LPA
Mumbai / Hybrid

✓ Java
✓ Spring
✓ SQL
✓ Banking
△ Kafka

[View JD]
[Generate Application]
[Reject]


---

31. Application Review Screen

JOB

Java Developer
XYZ Technologies

MATCH
92%

WHY?

✓ Java
✓ Banking
✓ 2+ years
✓ SQL
✓ Production experience

GAPS

△ Kafka
△ AWS

RESUME

[View]
[Download]

AI-generated answers

[Review]

APPLICATION

[Approve]
[Reject]


---

32. Fraud Detection

Use a risk score:

0-20  LOW
21-40 MEDIUM
41-60 HIGH
61+   BLOCK

Signals:

company website absent
domain mismatch
payment request
suspicious recruiter
unusual email
duplicate job
salary anomaly
job description anomaly
urgency manipulation
external payment link


---

33. LLM Architecture

Do not let one giant agent control everything.

Use specialized components.

JobParser
MatchAgent
FraudAgent
ResumeAgent
AnswerAgent
ApplicationPlanner
ReviewAgent

The orchestration layer controls them.

Example:

Job
 ↓
Parser
 ↓
Validator
 ↓
Matcher
 ↓
Fraud Agent
 ↓
Decision Engine


---

34. Structured AI Output

Every model call should return JSON schema.

Example:

{
  "score": 91,
  "decision": "QUALIFIED",
  "matched_requirements": [],
  "missing_requirements": [],
  "hard_failures": [],
  "evidence": [],
  "confidence": 0.94
}

Never rely on:

"Looks like a good job for you!"

That is not an API contract. It is motivational wallpaper.


---

35. Prompt System

Store prompts in:

packages/matching/prompts/

Version them:

match_v1
match_v2
resume_v1
fraud_v1
answer_v1

Every model execution stores:

prompt_version
model
input_hash
output
latency
token_usage
result


---

36. AI Cost Optimization

Don't send every JD to the strongest model.

Pipeline:

Rules
 ↓
Cheap model
 ↓
Strong model only for qualified jobs

Example:

500 discovered
 ↓
300 rule-filtered
 ↓
150 AI-scored
 ↓
50 strong-model analyzed
 ↓
30 application candidates


---

37. Notifications

Implement:

Desktop
Telegram
Email

Later:

WhatsApp

Notifications:

🔥 High priority job

Java Backend Engineer
Company: XYZ
Match: 94%
Salary: ₹14-20L
Freshness: 2 hours

Action required:
Human review


---

38. Scheduling

Initial:

07:30
Morning discovery

11:30
Refresh

15:30
Refresh

19:30
Final refresh

But don't blindly run all sources every time.

Use source-specific schedules.


---

39. Discovery Strategy

Priority:

Tier 1

Official company career pages / supported ATS feeds.

Tier 2

Official platform APIs / supported integrations.

Tier 3

Permitted job feeds.

Tier 4

Human-assisted platform discovery.

This architecture is better than making aggregators the single source of truth.

There is also a practical reason to prioritize direct employer ATS links: community projects are already focusing on indexing direct Workday/Lever-style application links because aggregators often contain duplicates or stale listings. That's anecdotal rather than authoritative evidence, but it's directionally useful. 


---

40. Company Intelligence

Create:

company_profile

Store:

name
domain
industry
size
locations
careers_url
ats
verification_status
known_scam_signals
salary_information

Eventually:

company_fit_score

based on:

product company
technology
salary
career growth
location
industry
previous applications
response rate


---

41. Application Prioritization

Final score:

Priority =
Match Score
× Job Freshness
× Company Quality
× Compensation Fit
× Application Probability

Example:

Job A
Match       95
Freshness   100
Company     90
Salary      95

Priority: 91.8


---

42. The Learning Loop

This is where the project becomes genuinely interesting.

After 100+ applications:

Applications
       ↓
Responses
       ↓
Interviews
       ↓
Offers
       ↓
Model learns

Measure:

source → interview rate

role → interview rate

company → response rate

resume variant → response rate

match score → interview probability

skills → interview probability

Eventually the system could discover:

SDET jobs:
8.2% interview rate

Java backend:
5.7%

Generic software engineer:
2.1%

Then the engine adjusts priority.


---

43. MVP Definition

Don't build the dashboard first.

Don't build WhatsApp first.

Don't build 10 adapters.

Don't build a fancy AI swarm because Antigravity lets you summon twelve agents like an overexcited wizard.

MVP:

Candidate profile
+
Master resume
+
One job source
+
Job normalization
+
Deduplication
+
Validation
+
Match score
+
Resume tailoring
+
Application preparation
+
Human approval
+
Application tracking

That's enough to prove the system.


---

44. Development Roadmap

Phase 0: Foundation

Deliverables

Repository
Python environment
Next.js app
FastAPI
Database
Docker
CI
AGENTS.md
Architecture docs

Acceptance

pytest passes
frontend builds
backend starts
database migration works


---

45. Phase 1: Candidate Intelligence

Build:

CandidateProfile
CandidateFact
Resume
ResumeVersion

Acceptance:

Can import master resume
Can extract candidate facts
Can mark facts verified
Can display profile


---

46. Phase 2: Job Engine

Build:

Job
JobSource
JobSnapshot
Normalizer
Deduplicator

Acceptance:

100 fixture jobs
→ normalized successfully

Duplicates:
≥95% correctly identified


---

47. Phase 3: Validation

Build:

JobValidator
CompanyValidator
FraudDetector
FreshnessCalculator

Acceptance:

System correctly identifies seeded:

expired
duplicate
fake
suspicious
valid

test cases.


---

48. Phase 4: Matching

Implement deterministic scoring first.

Then AI.

Acceptance:

Known good jobs
→ >85

Known bad jobs
→ <60

Build a test dataset of at least:

100 JDs


---

49. Phase 5: Resume Engine

Implement:

Master resume
Variants
Tailoring
Fact guard
ATS validation
PDF generation

Acceptance:

Every generated resume:

contains no unverified claims
passes structural validation
is readable
has correct contact information


---

50. Phase 6: Application Planner

Build:

ApplicationPlan
SourcePolicy
HumanTask
ApplicationStateMachine

Acceptance:

System correctly decides:

automatic where permitted
human-assisted where necessary
blocked where prohibited


---

51. Phase 7: First Application Adapter

Start with one source only.

I recommend choosing the first source based on the current source policy and an accessible, permitted workflow rather than starting with LinkedIn.

For LinkedIn specifically, automation should remain human-assisted because LinkedIn explicitly prohibits unauthorized automated scraping and activity. 


---

52. Phase 8: End-to-End Dry Run

Run:

100 jobs

No actual submissions.

Pipeline:

Discovery
↓
Validation
↓
Matching
↓
Resume
↓
Application
↓
Human review
↓
STOP

Inspect every result.


---

53. Phase 9: Controlled Production

Start:

5 applications/day

Then:

10/day
20/day

Only increase once:

accuracy stable
duplicates low
wrong applications low
resume quality stable
submission reliability stable

Do not optimize for application count until you know the machine is not enthusiastically applying you to jobs for underwater basket-weaving.


---

54. Phase 10: Analytics

Build:

Applications
Response
Interview
Offer

Then:

Source performance
Role performance
Company performance
Resume performance


---

55. Phase 11: Multi-Source

Add adapters one at a time.

Suggested priority:

1. Direct ATS/company career pages
2. Permitted job feed/API
3. Naukri according to its current permitted mechanisms
4. Other supported sources
5. LinkedIn human-assisted


---

56. Antigravity Development Strategy

This is where I'd use your biggest advantage.

Don't ask one Antigravity agent to build the whole thing.

Use parallel specialized agents. Antigravity supports asynchronous agents, browser interaction, subagents, artifacts and workspaces/worktrees, which makes this approach particularly suitable. 

Agent 1: Architect

Responsibilities:

architecture
schemas
interfaces
ADRs
technical decisions

Agent 2: Backend

FastAPI
database
services
repositories

Agent 3: AI

matching
prompts
structured outputs
fact verification

Agent 4: Browser

Playwright
source adapters
human intervention

Agent 5: Frontend

dashboard
job feed
review UI
application UI

Agent 6: QA

unit tests
integration tests
fixtures
regression

Agent 7: Security

secrets
auth
PII
logging
permissions


---

57. AGENTS.md

This should become the constitution of the repository.

Tell Antigravity:

You are working on JobPilot.

Never:
- fabricate candidate information
- bypass CAPTCHA
- bypass MFA
- bypass access controls
- circumvent platform restrictions
- submit an application without configured authorization
- expose credentials
- commit secrets

Always:
- use typed interfaces
- write tests
- log important state changes
- use source policies
- preserve candidate fact integrity
- make destructive actions require explicit approval
- update documentation when architecture changes

This is one of the first files I would create.

Antigravity explicitly supports project-level agent instructions through AGENTS.md, alongside skills and custom tools. 


---

58. Definition of Done

The project isn't done when:

"the browser clicked Apply"

It is done when:

✓ Job discovered
✓ Job legitimate
✓ Job fresh
✓ Duplicate checked
✓ Candidate match calculated
✓ Match rationale available
✓ Resume generated
✓ Resume fact integrity passed
✓ Application fields prepared
✓ Required human actions identified
✓ Permitted execution completed
✓ Submission verified
✓ Application stored
✓ Evidence stored
✓ Notification delivered


---

59. Production Success Metrics

Technical

Job parsing accuracy          >95%
Duplicate detection           >95%
Fact integrity                100%
Application tracking          >99%
Submission verification       >95%
System uptime                 >99%

Career

Don't obsess over:

applications/day

Measure:

qualified applications/week
recruiter responses
interviews
interview/application %
offers
offer/application %

The real KPI is:

> Interview opportunities generated per hour of your time.




---

60. Security Requirements

The system handles extremely sensitive information.

Protect:

Phone
Email
Resume
Address
Employment history
Education
Job-search activity
Platform sessions
Cookies
Potentially login credentials

Never:

commit .env
log passwords
store raw OTPs
store session cookies in database
send credentials to LLM
send unnecessary PII to external models

Use:

.env
secret manager
encrypted storage
redacted logs
least privilege


---

61. AI Privacy Layer

Before sending a JD/profile to an external model:

PII minimization

For example, the matching model doesn't need:

phone number
home address
email

It needs:

skills
experience
projects
education
location preference

Resume-generation service may need contact fields, but only at the final rendering step.


---

62. Testing Strategy

Unit

scoring
deduplication
validation
fact guard
resume selection

Integration

DB
LLM
PDF
source adapters

E2E

Job
→ validation
→ match
→ resume
→ application

Regression

Every bug becomes a test.


---

63. Golden Dataset

Create:

tests/fixtures/jobs/

with:

100 legitimate JDs
50 bad-fit JDs
20 fake/suspicious JDs
20 duplicate JDs
10 expired JDs

And:

expected_score
expected_decision
expected_reason

This becomes the benchmark for every future model change.


---

64. AI Evaluation

Whenever you change:

model
prompt
scoring
candidate profile

run:

Golden Dataset

Compare:

false positives
false negatives
score drift
fabricated claims

Only promote a new version if it beats the previous one.


---

65. Final End-to-End User Experience

The finished system should eventually look like this:

Morning

JOBPILOT

382 new opportunities found

47 are relevant

18 are high priority

7 require review

You open the dashboard.


---

Job #1

Senior Java Developer
Company XYZ

Match: 94%
Validation: 98%
Freshness: 100%

Salary:
₹14-18 LPA

Why you're a fit:
✓ Java
✓ Banking
✓ 2+ years
✓ Production systems
✓ SQL
✓ Automation

Missing:
△ Kafka

Recommended resume:
Java Backend v4

Click:

REVIEW APPLICATION


---

System

Resume generated

Integrity:
PASS

Application fields:
18/18 prepared

Screening:
3 questions

Human actions:
1

You review.


---

Application

SUBMIT

If the platform supports the mechanism:

submission

If it doesn't:

Human task:
Complete application in browser

[OPEN APPLICATION]


---

After submission

Application verified

Application ID:
XYZ-293819

Submitted:
13 Aug 2026, 10:42 AM

Resume:
java_backend_v4.pdf

Status:
APPLIED

Now it enters the pipeline.


---

66. Final Architecture

The system eventually becomes:

JOBPILOT
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
   DISCOVERY          INTELLIGENCE       EXECUTION
         │                 │                 │
         │           ┌─────┴─────┐           │
         │           │           │           │
         ▼           ▼           ▼           ▼
    Sources       Matching    Validation   Application
         │           │           │           │
         └───────────┼───────────┼───────────┘
                     │
                     ▼
                DECISION ENGINE
                     │
        ┌────────────┼─────────────┐
        ▼            ▼             ▼
      Reject      Review       Apply/Prepare
                                   │
                                   ▼
                             Human Gateway
                                   │
                                   ▼
                              Submission
                                   │
                                   ▼
                               Tracking
                                   │
                                   ▼
                              Analytics
                                   │
                                   ▼
                             LEARNING LOOP


---

67. Development Order I Recommend

Don't deviate from this order unless an actual technical dependency forces it.

01. Repository + AGENTS.md
02. Architecture + ADRs
03. Candidate profile
04. Verified facts
05. Database
06. Job schema
07. Job normalization
08. Deduplication
09. Validation
10. Fraud detection
11. Deterministic match engine
12. LLM match engine
13. Resume variants
14. Resume tailoring
15. Resume integrity guard
16. Application planner
17. Source-policy engine
18. Human intervention engine
19. First permitted source
20. Dry-run pipeline
21. Dashboard
22. Controlled production
23. Analytics
24. Learning loop
25. Additional sources


---

68. What You + Antigravity Should Build First

Do not start by touching Naukri or LinkedIn.

Start with:

Phase 1
Candidate → JD → Match → Resume → Application Plan

using local fixtures.

The first milestone should be:

> Give the engine a candidate profile + 20 job descriptions and receive a ranked list of legitimate jobs, with match explanations, rejection reasons, and a tailored resume/application package for every qualified job.



Only after that works should browser execution enter the picture.

That gives us a clean separation:

CORE ENGINE
                     │
         ┌───────────┴───────────┐
         │                       │
    Intelligence             Execution
         │                       │
         │              source-specific adapters
         │                       │
         ▼                       ▼
    Always reusable       policy-dependent

That is the architecture I would commit to. The intelligence layer becomes yours; individual platforms become replaceable adapters.

And importantly, we're not building a brittle “Naukri bot.” We're building a candidate operating system. If Naukri changes tomorrow, the Naukri adapter may break. The candidate profile, fact system, matching engine, resume engine, fraud engine, analytics, and application tracker remain intact.

Google's current Antigravity architecture is actually unusually well suited to this development method because it can run parallel agents, browser tasks, asynchronous work, skills/MCP integrations and persistent project instructions. 

Recommended next implementation artifact: convert this PRD into a concrete v0.1 engineering specification containing the database schema, API contracts, folder structure, state machines, source adapter interfaces, JSON schemas, Antigravity AGENTS.md, and a phase-by-phase task backlog that you can feed to Antigravity one task at a time. That is the point where we stop discussing the robot and start assembling the poor thing.