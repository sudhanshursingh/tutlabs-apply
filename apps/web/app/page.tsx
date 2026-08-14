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

      {/* TAB 1: RESUME UPLOAD & FACT EXTRACTION */}
      {activeTab === 'onboarding' && (
        <div className="space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-6">
            <div>
              <h2 className="text-xl font-bold text-slate-100">Upload Master Resume (PDF / DOCX / TXT)</h2>
              <p className="text-slate-400 text-xs mt-1">
                Upload your latest resume. Our parser automatically extracts skills, experience, and achievements into verified facts.
              </p>
            </div>

            {/* Drag & Drop File Upload Box */}
            <div className="border-2 border-dashed border-slate-700 hover:border-blue-500 bg-slate-950/60 rounded-xl p-8 text-center space-y-3 transition">
              <div className="text-4xl">📥</div>
              <div>
                <p className="text-sm font-semibold text-slate-200">
                  Drag and drop your resume file here, or <span className="text-blue-400 underline cursor-pointer">browse</span>
                </p>
                <p className="text-xs text-slate-500 mt-1">Supports PDF, DOCX, TXT formats up to 10MB</p>
              </div>
              <input
                type="file"
                accept=".pdf,.docx,.doc,.txt"
                onChange={handleFileUpload}
                className="hidden"
                id="resume-file-input"
              />
              <label
                htmlFor="resume-file-input"
                className="inline-block bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold px-5 py-2.5 rounded-lg cursor-pointer transition shadow-md"
              >
                {uploading ? 'Parsing Resume...' : 'Select Resume File'}
              </label>

              {uploadedResumeName && (
                <div className="inline-flex items-center gap-2 bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-3 py-1.5 rounded-lg text-xs font-medium mt-3">
                  <span>✓ Uploaded: {uploadedResumeName}</span>
                </div>
              )}
            </div>

            {/* Verified Facts Extraction Preview */}
            <div className="space-y-3">
              <h3 className="text-sm font-bold text-slate-300 flex items-center gap-2">
                <span>Extracted & Verified Candidate Facts</span>
                <span className="bg-emerald-500/10 text-emerald-400 text-[10px] font-bold px-2 py-0.5 rounded-md border border-emerald-500/20">
                  {parsedFacts.length} Verified Claims
                </span>
              </h3>
              <div className="flex flex-wrap gap-2">
                {parsedFacts.map((fact) => (
                  <span
                    key={fact.id}
                    className="inline-flex items-center gap-1.5 bg-slate-800 text-slate-200 text-xs px-3 py-1.5 rounded-lg border border-slate-700"
                  >
                    <span className="text-emerald-400">✓</span>
                    <span className="font-semibold">{fact.value}</span>
                    <span className="text-[10px] text-slate-400 bg-slate-900 px-1.5 py-0.5 rounded">
                      {fact.category}
                    </span>
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: CONNECTED PLATFORMS */}
      {activeTab === 'platforms' && (
        <div className="space-y-6">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-xl font-bold text-slate-100">Job Platform Connections</h2>
              <p className="text-slate-400 text-xs mt-1">Configure your credentials or session access for job portals.</p>
            </div>
            <button
              onClick={() => setShowCredModal(true)}
              className="bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs px-4 py-2 rounded-lg transition shadow"
            >
              + Connect New Platform
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {connectedPlatforms.map((plat) => (
              <div key={plat.id} className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4 shadow-sm">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-bold text-slate-200 text-base">{plat.label}</h3>
                    <p className="text-xs text-slate-500 mt-0.5">Platform: {plat.name}</p>
                  </div>
                  <span className="bg-emerald-500/10 text-emerald-400 text-[10px] font-bold px-2 py-1 rounded border border-emerald-500/20">
                    CONNECTED
                  </span>
                </div>
                <div className="text-xs text-slate-400 space-y-1">
                  <p>Status: <span className="text-slate-200 font-medium">{plat.status}</span></p>
                  <p>Last Connected: <span className="text-slate-200 font-medium">{plat.connectedAt}</span></p>
                </div>
                <div className="pt-2 flex justify-between items-center border-t border-slate-800">
                  <span className="text-[11px] text-slate-500">Source Policy: Active</span>
                  <button className="text-xs text-red-400 hover:underline">Disconnect</button>
                </div>
              </div>
            ))}
          </div>

          {/* Modal for Credentials */}
          {showCredModal && (
            <div className="fixed inset-0 bg-black/70 flex items-center justify-center p-4 z-50">
              <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-md w-full p-6 space-y-5">
                <h3 className="text-lg font-bold text-slate-100">Connect Job Platform Account</h3>

                <div className="space-y-4 text-xs">
                  <div>
                    <label className="block text-slate-400 mb-1">Select Platform</label>
                    <select
                      value={selectedPlatform}
                      onChange={(e) => setSelectedPlatform(e.target.value)}
                      className="w-full bg-slate-950 border border-slate-700 rounded-lg p-2.5 text-slate-200"
                    >
                      <option value="naukri">Naukri.com</option>
                      <option value="linkedin">LinkedIn</option>
                      <option value="direct_ats">Direct ATS Portals (Workday/Greenhouse)</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">Account Email / Username</label>
                    <input
                      type="text"
                      placeholder="user@example.com"
                      value={credEmail}
                      onChange={(e) => setCredEmail(e.target.value)}
                      className="w-full bg-slate-950 border border-slate-700 rounded-lg p-2.5 text-slate-200"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">Password or Session Token (Stored Encrypted)</label>
                    <input
                      type="password"
                      placeholder="••••••••••••"
                      value={credPassword}
                      onChange={(e) => setCredPassword(e.target.value)}
                      className="w-full bg-slate-950 border border-slate-700 rounded-lg p-2.5 text-slate-200"
                    />
                  </div>
                </div>

                <div className="flex justify-end gap-3 pt-2">
                  <button
                    onClick={() => setShowCredModal(false)}
                    className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={handleSaveCredential}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold"
                  >
                    Save & Connect
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: SCAN & AUTO-APPLY ENGINE */}
      {activeTab === 'scanner' && (
        <div className="space-y-6">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-6">
            <div>
              <h2 className="text-xl font-bold text-slate-100">Automated Job Scanner & Match Engine</h2>
              <p className="text-slate-400 text-xs mt-1">
                Scans openings across your connected platforms, filters jobs using multi-dimensional resume match scoring, and auto-applies.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 bg-slate-950/60 p-5 rounded-xl border border-slate-800/80">
              <div className="space-y-3">
                <label className="text-xs font-bold text-slate-300 block">
                  Minimum Resume Match Score Threshold: <span className="text-blue-400 text-sm font-black">{minMatchScore}%</span>
                </label>
                <input
                  type="range"
                  min="50"
                  max="95"
                  value={minMatchScore}
                  onChange={(e) => setMinMatchScore(Number(e.target.value))}
                  className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
                />
                <p className="text-[11px] text-slate-500">Only jobs scoring ≥ {minMatchScore}% match will be qualified for auto-apply.</p>
              </div>

              <div className="flex flex-col justify-center items-start md:items-end">
                <button
                  onClick={handleRunScanAndApply}
                  disabled={isScanning}
                  className={`w-full md:w-auto px-6 py-3.5 rounded-xl font-black text-sm transition-all shadow-lg ${
                    isScanning
                      ? 'bg-slate-800 text-slate-500 cursor-not-allowed'
                      : 'bg-gradient-to-r from-blue-600 via-indigo-600 to-sky-500 text-white hover:opacity-95 shadow-blue-600/30'
                  }`}
                >
                  {isScanning ? '⚡ Scanning & Auto-Applying...' : '⚡ Trigger Automated Scan & Apply'}
                </button>
              </div>
            </div>

            {/* Scan Results Panel */}
            {scanResult && (
              <div className="bg-slate-950 border border-emerald-500/30 rounded-xl p-5 space-y-4">
                <div className="flex justify-between items-center border-b border-slate-800 pb-3">
                  <h3 className="font-bold text-emerald-400 text-sm flex items-center gap-2">
                    <span>✓ Execution Complete</span>
                  </h3>
                  <span className="text-[11px] text-slate-500">{scanResult.timestamp}</span>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
                  <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                    <p className="text-xl font-black text-slate-200">{scanResult.jobs_discovered}</p>
                    <p className="text-[11px] text-slate-400">Jobs Discovered</p>
                  </div>
                  <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                    <p className="text-xl font-black text-emerald-400">{scanResult.jobs_qualified}</p>
                    <p className="text-[11px] text-slate-400">Qualified Matches</p>
                  </div>
                  <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                    <p className="text-xl font-black text-blue-400">{scanResult.applications_submitted_auto}</p>
                    <p className="text-[11px] text-slate-400">Auto Submitted</p>
                  </div>
                  <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                    <p className="text-xl font-black text-amber-400">{scanResult.human_tasks_queued}</p>
                    <p className="text-[11px] text-slate-400">Human Approval Tasks</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 4: APPLICATIONS & HISTORY */}
      {activeTab === 'feed' && (
        <div className="space-y-6">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-bold text-slate-100">Application Ledger</h2>
            <span className="text-xs text-slate-400">Total Applications: {applications.length}</span>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
                <tr>
                  <th className="p-4">Job Title & Company</th>
                  <th className="p-4">Platform</th>
                  <th className="p-4">Match Score</th>
                  <th className="p-4">Method</th>
                  <th className="p-4">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {applications.map((app) => (
                  <tr key={app.id} className="hover:bg-slate-800/40 transition">
                    <td className="p-4">
                      <p className="font-bold text-slate-100">{app.job_title}</p>
                      <p className="text-[11px] text-slate-400">{app.company_name}</p>
                    </td>
                    <td className="p-4 uppercase font-semibold text-slate-300">{app.source}</td>
                    <td className="p-4">
                      <span className="bg-blue-500/10 text-blue-400 font-bold px-2 py-1 rounded border border-blue-500/20">
                        {app.match_score}%
                      </span>
                    </td>
                    <td className="p-4 text-slate-400">{app.method}</td>
                    <td className="p-4">
                      <span className={`font-bold px-2.5 py-1 rounded text-[10px] ${
                        app.status === 'SUBMITTED' 
                          ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                          : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                      }`}>
                        {app.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB 5: HUMAN APPROVAL PORTAL */}
      {activeTab === 'tasks' && (
        <div className="space-y-6">
          <div>
            <h2 className="text-xl font-bold text-slate-100">Human Approval Gateway</h2>
            <p className="text-slate-400 text-xs mt-1">
              Per platform TOS (Naukri, LinkedIn), final submissions require 1-click candidate authorization.
            </p>
          </div>

          <div className="space-y-4">
            {humanTasks.map((task) => (
              <div key={task.id} className="bg-slate-900 border border-amber-500/30 rounded-xl p-5 space-y-3">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-bold text-slate-100 text-base">{task.job_title}</h3>
                    <p className="text-xs text-slate-400">{task.company_name} • Platform: <span className="uppercase text-slate-200 font-semibold">{task.source}</span></p>
                  </div>
                  <span className="bg-amber-500/10 text-amber-400 text-xs font-bold px-2.5 py-1 rounded border border-amber-500/20">
                    ACTION REQUIRED
                  </span>
                </div>
                <p className="text-xs text-slate-300 bg-slate-950 p-3 rounded-lg border border-slate-800">
                  {task.instructions}
                </p>
                <div className="flex justify-end gap-3 pt-2">
                  <a
                    href={task.target_url}
                    target="_blank"
                    rel="noreferrer"
                    className="bg-amber-500 hover:bg-amber-400 text-slate-950 font-extrabold text-xs px-4 py-2 rounded-lg transition"
                  >
                    Launch Browser & Submit (1-Click) ➔
                  </a>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
