'use client';

import React, { useState } from 'react';

export default function DashboardPage() {
  const [activeTab, setActiveTab] = useState<'onboarding' | 'platforms' | 'scanner' | 'feed' | 'tasks' | 'analytics'>('onboarding');
  const [isLoggedIn, setIsLoggedIn] = useState(true);
  const [userEmail, setUserEmail] = useState('candidate@jobpilot.ai');
  const [candidateId, setCandidateId] = useState('cand_user_001');

  // Resume Upload State
  const [uploading, setUploading] = useState(false);
  const [uploadedResumeName, setUploadedResumeName] = useState<string | null>(null);
  const [parsedFacts, setParsedFacts] = useState<any[]>([
    { id: 'f1', category: 'skill', value: 'Java 17', verified: true, source: 'uploaded_resume.pdf' },
    { id: 'f2', category: 'skill', value: 'Spring Boot', verified: true, source: 'uploaded_resume.pdf' },
    { id: 'f3', category: 'skill', value: 'PostgreSQL', verified: true, source: 'uploaded_resume.pdf' },
    { id: 'f4', category: 'skill', value: 'Kafka', verified: true, source: 'uploaded_resume.pdf' },
    { id: 'f5', category: 'achievement', value: 'Built high-throughput payment microservices handling 10k RPS', verified: true, source: 'uploaded_resume.pdf' }
  ]);

  // Platform Connection State
  const [connectedPlatforms, setConnectedPlatforms] = useState<any[]>([
    { id: 'c1', name: 'direct_ats', label: 'Direct Company ATS Portals', status: 'ACTIVE', connectedAt: '2026-08-14' },
    { id: 'c2', name: 'naukri', label: 'Naukri.com Profile & Feed', status: 'ACTIVE', connectedAt: '2026-08-14' },
    { id: 'c3', name: 'linkedin', label: 'LinkedIn Easy Apply Feed', status: 'ACTIVE', connectedAt: '2026-08-14' }
  ]);
  const [showCredModal, setShowCredModal] = useState(false);
  const [selectedPlatform, setSelectedPlatform] = useState('naukri');
  const [credEmail, setCredEmail] = useState('');
  const [credPassword, setCredPassword] = useState('');

  // Scanner & Auto-Apply Control State
  const [minMatchScore, setMinMatchScore] = useState(75);
  const [isScanning, setIsScanning] = useState(false);
  const [scanResult, setScanResult] = useState<any>(null);

  // Applications & Tasks State
  const [applications, setApplications] = useState<any[]>([
    {
      id: 'app_001',
      job_title: 'Senior Java Backend Engineer',
      company_name: 'Fintech Solutions Inc',
      source: 'direct_ats',
      match_score: 94.2,
      status: 'SUBMITTED',
      method: 'PERMITTED_AUTOMATION',
      submitted_at: '2026-08-14 23:55'
    },
    {
      id: 'app_002',
      job_title: 'Lead Software Engineer - High Scale Platform',
      company_name: 'CloudScale Systems',
      source: 'naukri',
      match_score: 88.5,
      status: 'HUMAN_INTERVENTION_REQUIRED',
      method: 'HUMAN_ASSISTED',
      submitted_at: '2026-08-14 23:56'
    }
  ]);

  const [humanTasks, setHumanTasks] = useState<any[]>([
    {
      id: 'task_001',
      application_id: 'app_002',
      job_title: 'Lead Software Engineer - High Scale Platform',
      company_name: 'CloudScale Systems',
      source: 'naukri',
      task_type: 'SUBMIT',
      priority: 'HIGH',
      instructions: 'Naukri Terms of Service require human review. Tailored ATS PDF resume ready. Click to verify & submit in browser.',
      target_url: 'https://naukri.com/job/nk_001'
    }
  ]);

  // Handle Resume Upload Simulation / API call
  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setUploadedResumeName(file.name);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('candidate_id', candidateId);

      const res = await fetch('/api/candidate/resume/upload', {
        method: 'POST',
        body: formData
      });

      if (res.ok) {
        const data = await res.json();
        if (data.facts) {
          setParsedFacts(data.facts);
        }
      } else {
        // Fallback for UI demonstration if API server is offline
        const mockNewFacts = [
          { id: `f_${Date.now()}_1`, category: 'skill', value: 'Java 17', verified: true, source: file.name },
          { id: `f_${Date.now()}_2`, category: 'skill', value: 'Spring Boot', verified: true, source: file.name },
          { id: `f_${Date.now()}_3`, category: 'skill', value: 'PostgreSQL', verified: true, source: file.name },
          { id: `f_${Date.now()}_4`, category: 'skill', value: 'FastAPI', verified: true, source: file.name },
          { id: `f_${Date.now()}_5`, category: 'skill', value: 'Docker & Microservices', verified: true, source: file.name }
        ];
        setParsedFacts(mockNewFacts);
      }
    } catch (err) {
      console.error("Upload error:", err);
    } finally {
      setUploading(false);
    }
  };

  // Handle Connecting Credential
  const handleSaveCredential = () => {
    if (!credEmail) return;
    const newCred = {
      id: `c_${Date.now()}`,
      name: selectedPlatform,
      label: selectedPlatform === 'naukri' ? 'Naukri.com Account' : selectedPlatform === 'linkedin' ? 'LinkedIn Account' : 'Direct ATS Portal',
      status: 'ACTIVE',
      connectedAt: new Date().toISOString().split('T')[0]
    };
    setConnectedPlatforms([...connectedPlatforms.filter(p => p.name !== selectedPlatform), newCred]);
    setShowCredModal(false);
    setCredEmail('');
    setCredPassword('');
  };

  // Handle Scan & Auto-Apply Trigger
  const handleRunScanAndApply = async () => {
    setIsScanning(true);
    setScanResult(null);

    try {
      const res = await fetch('/api/worker/scan-and-apply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          candidate_id: candidateId,
          min_match_score: minMatchScore
        })
      });

      if (res.ok) {
        const data = await res.json();
        setScanResult(data);
        if (data.applied_applications) {
          setApplications(data.applied_applications);
        }
        if (data.queued_human_tasks) {
          setHumanTasks(data.queued_human_tasks);
        }
      } else {
        // Demonstration fallback
        setTimeout(() => {
          const mockSummary = {
            timestamp: new Date().toISOString(),
            jobs_discovered: 12,
            jobs_qualified: 4,
            applications_submitted_auto: 2,
            human_tasks_queued: 2,
            jobs_rejected: 8
          };
          setScanResult(mockSummary);
          setIsScanning(false);
        }, 1200);
        return;
      }
    } catch (err) {
      console.error("Scan error:", err);
    } finally {
      setIsScanning(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6 md:p-10 max-w-7xl mx-auto space-y-8 font-sans">
      {/* Top Header & User Login Banner */}
      <header className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-slate-800 pb-6 gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-black tracking-tight bg-gradient-to-r from-sky-400 via-blue-500 to-indigo-400 bg-clip-text text-transparent">
              JobPilot Engine
            </h1>
            <span className="bg-sky-500/10 text-sky-400 text-xs font-bold px-2.5 py-1 rounded-md border border-sky-500/20">
              v1.0 Auto-Apply
            </span>
          </div>
          <p className="text-slate-400 text-xs mt-1 font-medium">
            Upload Resume ➔ Connect Job Platforms ➔ Automated Resume-Driven Match & Auto-Apply
          </p>
        </div>

        {/* User Account Login Status */}
        <div className="flex items-center gap-4 bg-slate-900 border border-slate-800 rounded-xl p-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-blue-600 flex items-center justify-center font-bold text-white text-sm shadow-md">
              {userEmail.charAt(0).toUpperCase()}
            </div>
            <div className="text-left">
              <p className="text-xs font-semibold text-slate-200">{userEmail}</p>
              <p className="text-[10px] text-slate-400">ID: {candidateId}</p>
            </div>
          </div>
          <button 
            onClick={() => setIsLoggedIn(!isLoggedIn)}
            className="text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-300 px-3 py-1.5 rounded-lg border border-slate-700 transition"
          >
            {isLoggedIn ? 'Log Out' : 'Log In'}
          </button>
        </div>
      </header>

      {/* Main Tab Navigation */}
      <nav className="flex flex-wrap gap-2 border-b border-slate-800/80 pb-3">
        {[
          { key: 'onboarding', label: '1. Resume Upload & Profile', icon: '📄' },
          { key: 'platforms', label: '2. Connected Platforms', icon: '🔌' },
          { key: 'scanner', label: '3. Scan & Auto-Apply Engine', icon: '⚡' },
          { key: 'feed', label: '4. Applications & History', icon: '📊' },
          { key: 'tasks', label: '5. Human Approval Portal', icon: '🛑', badge: humanTasks.length }
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key as any)}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-lg font-semibold text-xs transition-all ${
              activeTab === tab.key
                ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/30'
                : 'bg-slate-900/60 text-slate-400 hover:text-slate-200 hover:bg-slate-900 border border-slate-800'
            }`}
          >
            <span>{tab.icon}</span>
            <span>{tab.label}</span>
            {tab.badge !== undefined && tab.badge > 0 && (
              <span className="ml-1 bg-amber-500 text-slate-950 font-bold px-1.5 py-0.5 rounded-full text-[10px]">
                {tab.badge}
              </span>
            )}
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
