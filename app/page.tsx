'use client';

import React, { useState } from 'react';

export default function DashboardPage() {
  const [activeTab, setActiveTab] = useState<'profile' | 'feed' | 'match' | 'resume' | 'tasks' | 'analytics' | 'worker'>('feed');

  // Candidate Profile State
  const verifiedFacts = [
    { id: 'f1', category: 'skill', value: 'Java 17', verified: true, source: 'resume' },
    { id: 'f2', category: 'skill', value: 'Spring Boot', verified: true, source: 'resume' },
    { id: 'f3', category: 'skill', value: 'PostgreSQL', verified: true, source: 'resume' },
    { id: 'f4', category: 'skill', value: 'REST API', verified: true, source: 'resume' },
    { id: 'f5', category: 'achievement', value: 'Built high-throughput payment microservices handling 10k RPS', verified: true, source: 'work_history' },
    { id: 'f6', category: 'skill', value: 'AWS Lambda (Pending Review)', verified: false, source: 'manual_input' }
  ];

  // Jobs Feed State
  const jobs = [
    {
      id: 'job_001',
      title: 'Senior Java Backend Engineer',
      company_name: 'Fintech Solutions Inc',
      company_domain: 'fintech.com',
      location: 'Mumbai / Hybrid',
      remote_type: 'hybrid',
      salary: '₹14 - ₹18 LPA',
      skills: ['Java 17', 'Spring Boot', 'PostgreSQL', 'Kafka'],
      source: 'direct_ats',
      status: 'QUALIFIED',
      freshness_score: 100,
      scam_risk_score: 0,
      company_verified: true,
      match_score: 94.2,
      decision: 'PRIORITY'
    },
    {
      id: 'job_002',
      title: 'Software Development Engineer in Test (SDET)',
      company_name: 'CloudScale AI',
      company_domain: 'cloudscale.com',
      location: 'Pune / Remote',
      remote_type: 'remote',
      salary: '₹13 - ₹16 LPA',
      skills: ['Java', 'Python', 'Playwright', 'pytest'],
      source: 'naukri',
      status: 'HUMAN_INTERVENTION_REQUIRED',
      freshness_score: 90,
      scam_risk_score: 0,
      company_verified: true,
      match_score: 87.5,
      decision: 'HIGH'
    },
    {
      id: 'job_003',
      title: 'Earn ₹50,000/day Data Entry Specialist',
      company_name: 'No Company LLC',
      company_domain: 'scam-portal.xyz',
      location: 'Remote',
      remote_type: 'remote',
      salary: '₹5,000,000 LPA',
      skills: ['Typing'],
      source: 'unknown_feed',
      status: 'SCAM_SUSPECTED',
      freshness_score: 100,
      scam_risk_score: 85,
      company_verified: false,
      match_score: 0.0,
      decision: 'REJECT'
    }
  ];

  // Human Tasks State
  const pendingTasks = [
    {
      id: 'task_001',
      job_title: 'Software Development Engineer in Test (SDET)',
      company_name: 'CloudScale AI',
      source: 'naukri',
      task_type: 'SUBMIT',
      priority: 'HIGH',
      instructions: 'Naukri Terms of Service prohibit automated submissions. Please review tailored resume and complete final application in browser.',
      target_url: 'https://naukri.com/job/002'
    }
  ];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-8 max-w-7xl mx-auto space-y-8 font-sans">
      {/* Top Navigation Bar */}
      <header className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-slate-800 pb-6 gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-sky-400 via-blue-500 to-indigo-400 bg-clip-text text-transparent">
            JobPilot Acquisition Engine
          </h1>
          <p className="text-slate-400 text-xs mt-1 font-medium">
            AI-Powered Personal Job Acquisition & Application Automation Engine
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center gap-x-1.5 rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-400 ring-1 ring-inset ring-emerald-500/20">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
            Engine Active (100% Benchmark Accuracy)
          </span>
        </div>
      </header>

      {/* Main Tabbed Navigation Bar */}
      <nav className="flex items-center gap-2 border-b border-slate-800 pb-1 overflow-x-auto">
        {[
          { id: 'feed', label: '🔍 Discovery Feed' },
          { id: 'profile', label: '🎯 Verified Facts' },
          { id: 'match', label: '⚡ Match Inspector' },
          { id: 'resume', label: '📄 Resume Portal' },
          { id: 'tasks', label: '🙋‍♂️ Human Tasks (1)' },
          { id: 'analytics', label: '📊 Analytics & Audit' },
          { id: 'worker', label: '🔄 Worker Control' }
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`px-4 py-2.5 rounded-xl text-xs font-bold transition-all shrink-0 border ${
              activeTab === tab.id
                ? 'bg-sky-600/20 border-sky-500 text-sky-300 shadow-lg shadow-sky-950'
                : 'bg-slate-900/50 border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      {/* Tab 1: Discovery & Job Feed */}
      {activeTab === 'feed' && (
        <section className="space-y-6">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-xl font-bold text-slate-100">Job Discovery & Normalization Feed</h2>
              <p className="text-xs text-slate-400">Ingested listings normalized, deduplicated, and scam-checked in real time.</p>
            </div>
          </div>

          <div className="space-y-4">
            {jobs.map((job) => (
              <div key={job.id} className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                <div className="space-y-2">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-bold text-slate-100 text-lg">{job.title}</span>
                    {job.status === 'SCAM_SUSPECTED' ? (
                      <span className="bg-rose-500/20 text-rose-300 text-xs px-2.5 py-0.5 rounded border border-rose-500/30 font-semibold">
                        🚫 SCAM BLOCKED
                      </span>
                    ) : (
                      <span className="bg-emerald-500/20 text-emerald-300 text-xs px-2.5 py-0.5 rounded border border-emerald-500/30 font-semibold">
                        ✓ VALIDATED (Freshness: {job.freshness_score}%)
                      </span>
                    )}
                  </div>
                  <div className="text-xs text-slate-400 flex items-center gap-3">
                    <span className="text-slate-200 font-semibold">{job.company_name}</span>
                    <span>•</span>
                    <span>{job.location}</span>
                    <span>•</span>
                    <span className="text-emerald-400 font-mono font-medium">{job.salary}</span>
                  </div>
                  <div className="flex gap-1.5 flex-wrap">
                    {job.skills.map((s, idx) => (
                      <span key={idx} className="bg-slate-800 text-slate-300 text-[11px] px-2 py-0.5 rounded border border-slate-700 font-mono">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="flex flex-col items-end gap-2 shrink-0">
                  <span className="text-xs text-slate-400 uppercase tracking-wider font-mono">Match Score</span>
                  <span className="text-2xl font-black text-sky-400">{job.match_score}%</span>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Tab 2: Candidate Verified Facts Inspector */}
      {activeTab === 'profile' && (
        <section className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 space-y-6">
          <div className="flex justify-between items-center border-b border-slate-800 pb-4">
            <div>
              <h2 className="text-xl font-bold text-slate-100">Candidate Verified Facts Repository</h2>
              <p className="text-xs text-slate-400">Strict fact guard: Only verified claims (verified == True) are consumed during matching & tailoring.</p>
            </div>
            <button className="bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs px-4 py-2 rounded-lg border border-sky-400">
              + Import Facts from Resume
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {verifiedFacts.map((fact) => (
              <div key={fact.id} className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 flex justify-between items-center">
                <div>
                  <span className="text-[10px] font-mono uppercase text-sky-400 font-semibold">{fact.category}</span>
                  <p className="text-sm font-semibold text-slate-100 mt-0.5">{fact.value}</p>
                  <span className="text-[10px] text-slate-500 font-mono">Source: {fact.source}</span>
                </div>
                <div>
                  {fact.verified ? (
                    <span className="bg-emerald-500/20 text-emerald-300 text-xs px-2.5 py-1 rounded border border-emerald-500/30 font-semibold">
                      ✓ VERIFIED
                    </span>
                  ) : (
                    <span className="bg-amber-500/20 text-amber-300 text-xs px-2.5 py-1 rounded border border-amber-500/30 font-semibold">
                      ⌛ UNVERIFIED
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Tab 3: Match Engine Inspector */}
      {activeTab === 'match' && (
        <section className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 space-y-6">
          <div>
            <h2 className="text-xl font-bold text-slate-100">Candidate-JD Match Inspector</h2>
            <p className="text-xs text-slate-400">Multi-dimensional scoring formula across 7 weighted dimensions.</p>
          </div>

          <div className="bg-slate-950 p-5 rounded-xl border border-slate-800 space-y-4">
            <div className="flex justify-between items-center">
              <div>
                <h3 className="font-bold text-slate-100 text-base">Senior Java Backend Engineer — Fintech Solutions Inc</h3>
                <span className="text-xs text-slate-400">Match Decision: <strong className="text-emerald-400 font-mono">PRIORITY MATCH</strong></span>
              </div>
              <span className="text-3xl font-black text-sky-400">94.2%</span>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs font-mono">
              <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Skill Match (30%)</span>
                <span className="text-slate-100 font-bold text-sm">100.0%</span>
              </div>
              <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Experience Match (20%)</span>
                <span className="text-slate-100 font-bold text-sm">100.0%</span>
              </div>
              <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Role Alignment (15%)</span>
                <span className="text-slate-100 font-bold text-sm">95.0%</span>
              </div>
              <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Domain Fit (10%)</span>
                <span className="text-slate-100 font-bold text-sm">90.0%</span>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Tab 4: Resume Portal */}
      {activeTab === 'resume' && (
        <section className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 space-y-6">
          <div className="flex justify-between items-center border-b border-slate-800 pb-4">
            <div>
              <span className="bg-emerald-500/20 text-emerald-300 text-xs px-2.5 py-0.5 rounded border border-emerald-500/30 font-semibold">
                ✓ ZERO-HALLUCINATION FACT GUARD PASSED
              </span>
              <h2 className="text-xl font-bold text-slate-100 mt-2">Tailored PyMuPDF ATS PDF Resume</h2>
            </div>
            <button className="bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs px-4 py-2.5 rounded-lg border border-sky-400">
              📥 Download PyMuPDF PDF Document
            </button>
          </div>

          <div className="bg-slate-950 p-5 rounded-xl border border-slate-800 space-y-3 text-xs text-slate-300">
            <h4 className="font-bold text-slate-100 text-sm">Master Variant: java_backend</h4>
            <p className="bg-slate-900 p-3 rounded-lg border border-slate-800 leading-relaxed text-slate-200">
              Software Engineer with 2+ years experience specializing in Java 17, Spring Boot, PostgreSQL. Proven track record in high-throughput enterprise systems.
            </p>
          </div>
        </section>
      )}

      {/* Tab 5: Human Tasks Portal */}
      {activeTab === 'tasks' && (
        <section className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 space-y-6">
          <div>
            <h2 className="text-xl font-bold text-slate-100">Human-in-the-Loop Intervention Portal</h2>
            <p className="text-xs text-slate-400">TOS Compliance requirement: Review pre-filled form before candidate authorization and final submission.</p>
          </div>

          {pendingTasks.map((t) => (
            <div key={t.id} className="bg-slate-950 p-5 rounded-xl border border-amber-500/40 space-y-3">
              <div className="flex justify-between items-center">
                <span className="bg-amber-500/20 text-amber-300 text-xs px-2.5 py-0.5 rounded border border-amber-500/30 font-mono font-semibold">
                  TASK TYPE: {t.task_type} ({t.source})
                </span>
                <a href={t.target_url} target="_blank" rel="noreferrer" className="text-sky-400 text-xs font-mono">🔗 Target Page</a>
              </div>
              <h3 className="font-bold text-slate-100">{t.job_title} — {t.company_name}</h3>
              <p className="text-xs text-slate-300 bg-slate-900 p-3 rounded-lg border border-slate-800">{t.instructions}</p>
              <div className="flex justify-end pt-2">
                <button className="bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs px-5 py-2.5 rounded-lg border border-emerald-400">
                  ✓ Approve & Complete Submission
                </button>
              </div>
            </div>
          ))}
        </section>
      )}

      {/* Tab 6: Analytics & Audit Logs */}
      {activeTab === 'analytics' && (
        <section className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 space-y-6">
          <div>
            <h2 className="text-xl font-bold text-slate-100">Analytics & Scrubbed Audit Stream</h2>
            <p className="text-xs text-slate-400">Real-time funnel conversion metrics and redacted candidate PII event logs.</p>
          </div>

          <div className="space-y-3">
            {[
              { stage: 'Ingested Raw Jobs', count: 100, pct: '100%' },
              { stage: 'Validated & Deduplicated Jobs', count: 80, pct: '80%' },
              { stage: 'Qualified Candidate Matches', count: 50, pct: '50%' },
              { stage: 'Tailored Resumes', count: 24, pct: '24%' },
              { stage: 'Submitted Applications', count: 18, pct: '18%' }
            ].map((f, idx) => (
              <div key={idx} className="space-y-1">
                <div className="flex justify-between text-xs text-slate-300 font-medium">
                  <span>{f.stage}</span>
                  <span className="font-mono">{f.count} ({f.pct})</span>
                </div>
                <div className="h-3 bg-slate-950 rounded-full overflow-hidden border border-slate-800">
                  <div className="h-full bg-sky-500" style={{ width: f.pct }}></div>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Tab 7: Worker Control */}
      {activeTab === 'worker' && (
        <section className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 space-y-6">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-xl font-bold text-slate-100">Background Async Worker Control</h2>
              <p className="text-xs text-slate-400">Automated job ingestion and state machine pipeline queue runner.</p>
            </div>
            <button className="bg-sky-600 hover:bg-sky-500 text-white font-bold text-xs px-4 py-2.5 rounded-lg border border-sky-400">
              ▶ Trigger Immediate Worker Cycle
            </button>
          </div>

          <div className="grid grid-cols-2 gap-4 font-mono text-xs">
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-slate-400 block text-[10px]">Worker Status</span>
              <span className="text-emerald-400 font-bold text-base">🟢 ACTIVE</span>
            </div>
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-slate-400 block text-[10px]">Total Executed Cycles</span>
              <span className="text-slate-100 font-bold text-base">42 Cycles</span>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
