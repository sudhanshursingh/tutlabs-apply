'use client';

import React, { useState, useEffect } from 'react';
import { supabase } from '../apps/web/lib/supabaseClient';

export default function DashboardPage() {
  // Authentication State
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);
  const [authMode, setAuthMode] = useState<'login' | 'signup'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [authError, setAuthError] = useState<string | null>(null);
  const [authLoading, setAuthLoading] = useState(false);

  // User Session
  const [userId, setUserId] = useState<string>('');
  const [candidateId, setCandidateId] = useState<string>('');
  const [userEmail, setUserEmail] = useState<string>('');

  // Active Tab
  const [activeTab, setActiveTab] = useState<'onboarding' | 'platforms' | 'scanner' | 'feed' | 'tasks'>('onboarding');

  // Real Database State (ZERO DUMMY DATA)
  const [verifiedFacts, setVerifiedFacts] = useState<any[]>([]);
  const [connectedPlatforms, setConnectedPlatforms] = useState<any[]>([]);
  const [applications, setApplications] = useState<any[]>([]);
  const [humanTasks, setHumanTasks] = useState<any[]>([]);

  // Resume Upload State
  const [uploading, setUploading] = useState(false);
  const [uploadedResumeName, setUploadedResumeName] = useState<string | null>(null);

  // Platform Credential Modal State
  const [showCredModal, setShowCredModal] = useState(false);
  const [selectedPlatform, setSelectedPlatform] = useState('naukri');
  const [credUsername, setCredUsername] = useState('');
  const [credToken, setCredToken] = useState('');

  // Scanner & Auto-Apply Control State
  const [minMatchScore, setMinMatchScore] = useState(75);
  const [isScanning, setIsScanning] = useState(false);
  const [scanResult, setScanResult] = useState<any>(null);

  // Check saved session on load
  useEffect(() => {
    const savedUserId = localStorage.getItem('jobpilot_user_id');
    const savedCandId = localStorage.getItem('jobpilot_cand_id');
    const savedEmail = localStorage.getItem('jobpilot_user_email');

    if (savedUserId && savedCandId) {
      setUserId(savedUserId);
      setCandidateId(savedCandId);
      setUserEmail(savedEmail || 'user@jobpilot.ai');
      setIsAuthenticated(true);
    }
  }, []);

  // Fetch real data when authenticated
  useEffect(() => {
    if (isAuthenticated && candidateId) {
      fetchRealUserData();
    }
  }, [isAuthenticated, candidateId]);

  const fetchRealUserData = async () => {
    try {
      // 1. Fetch Verified Facts
      const factsRes = await fetch(`/api/candidate/facts/${candidateId}`);
      if (factsRes.ok) {
        const factsData = await factsRes.json();
        setVerifiedFacts(factsData || []);
      }

      // 2. Fetch Connected Credentials
      const credsRes = await fetch(`/api/sources/credentials?user_id=${userId}`);
      if (credsRes.ok) {
        const credsData = await credsRes.json();
        setConnectedPlatforms(credsData || []);
      }

      // 3. Fetch Applications
      const appsRes = await fetch(`/api/applications?candidate_id=${candidateId}`);
      if (appsRes.ok) {
        const appsData = await appsRes.json();
        setApplications(appsData || []);
      }

      // 4. Fetch Tasks
      const tasksRes = await fetch(`/api/tasks?candidate_id=${candidateId}`);
      if (tasksRes.ok) {
        const tasksData = await tasksRes.json();
        setHumanTasks(tasksData || []);
      }
    } catch (err) {
      console.error("Error fetching user data:", err);
    }
  };

  // Handle Authentication (Supabase + Local Backend API)
  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    setAuthLoading(true);

    try {
      if (authMode === 'signup') {
        // Try Supabase Auth first
        const { data: supaData, error: supaErr } = await supabase.auth.signUp({
          email,
          password,
          options: { data: { full_name: fullName } }
        });

        // Also register in backend API database
        const apiRes = await fetch('/api/auth/signup', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, password, full_name: fullName || 'Candidate' })
        });

        if (apiRes.ok) {
          const resData = await apiRes.json();
          setUserId(resData.user_id);
          setCandidateId(resData.candidate_id);
          setUserEmail(resData.email);
          localStorage.setItem('jobpilot_user_id', resData.user_id);
          localStorage.setItem('jobpilot_cand_id', resData.candidate_id);
          localStorage.setItem('jobpilot_user_email', resData.email);
          setIsAuthenticated(true);
        } else if (supaData?.user) {
          const uid = supaData.user.id;
          const cid = `cand_${uid.substring(0, 8)}`;
          setUserId(uid);
          setCandidateId(cid);
          setUserEmail(email);
          localStorage.setItem('jobpilot_user_id', uid);
          localStorage.setItem('jobpilot_cand_id', cid);
          localStorage.setItem('jobpilot_user_email', email);
          setIsAuthenticated(true);
        } else {
          const errData = await apiRes.json().catch(() => ({}));
          throw new Error(errData.detail || supaErr?.message || 'Failed to sign up');
        }
      } else {
        // Login Flow
        const { data: supaData, error: supaErr } = await supabase.auth.signInWithPassword({
          email,
          password
        });

        const apiRes = await fetch('/api/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, password })
        });

        if (apiRes.ok) {
          const resData = await apiRes.json();
          setUserId(resData.user_id);
          setCandidateId(resData.candidate_id);
          setUserEmail(resData.email);
          localStorage.setItem('jobpilot_user_id', resData.user_id);
          localStorage.setItem('jobpilot_cand_id', resData.candidate_id);
          localStorage.setItem('jobpilot_user_email', resData.email);
          setIsAuthenticated(true);
        } else if (supaData?.user) {
          const uid = supaData.user.id;
          const cid = `cand_${uid.substring(0, 8)}`;
          setUserId(uid);
          setCandidateId(cid);
          setUserEmail(email);
          localStorage.setItem('jobpilot_user_id', uid);
          localStorage.setItem('jobpilot_cand_id', cid);
          localStorage.setItem('jobpilot_user_email', email);
          setIsAuthenticated(true);
        } else {
          const errData = await apiRes.json().catch(() => ({}));
          throw new Error(errData.detail || supaErr?.message || 'Invalid email or password');
        }
      }
    } catch (err: any) {
      setAuthError(err.message || 'Authentication failed');
    } finally {
      setAuthLoading(false);
    }
  };

  const handleLogout = () => {
    supabase.auth.signOut();
    localStorage.removeItem('jobpilot_user_id');
    localStorage.removeItem('jobpilot_cand_id');
    localStorage.removeItem('jobpilot_user_email');
    setIsAuthenticated(false);
    setUserId('');
    setCandidateId('');
    setUserEmail('');
    setVerifiedFacts([]);
    setConnectedPlatforms([]);
    setApplications([]);
    setHumanTasks([]);
  };

  // Handle Real Resume Upload to Backend API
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
          setVerifiedFacts(data.facts);
        } else {
          fetchRealUserData();
        }
      } else {
        const errData = await res.json().catch(() => ({}));
        alert(`Upload error: ${errData.detail || 'Failed to parse resume'}`);
      }
    } catch (err) {
      console.error("Upload error:", err);
    } finally {
      setUploading(false);
    }
  };

  // Handle Real Platform Connection Save
  const handleSaveCredential = async () => {
    if (!credUsername) return;

    try {
      const res = await fetch('/api/sources/credentials', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          platform_name: selectedPlatform,
          username_or_email: credUsername,
          auth_token_or_cookie: credToken
        })
      });

      if (res.ok) {
        setShowCredModal(false);
        setCredUsername('');
        setCredToken('');
        fetchRealUserData();
      }
    } catch (err) {
      console.error("Save credential error:", err);
    }
  };

  // Handle Real Automated Scan & Apply Trigger
  const handleRunScanAndApply = async () => {
    if (verifiedFacts.length === 0) {
      alert("Please upload your master resume first to extract verified candidate facts before running the scanner.");
      return;
    }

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
        fetchRealUserData();
      } else {
        const errData = await res.json().catch(() => ({}));
        alert(`Scanner error: ${errData.detail || 'Failed to execute scanner'}`);
      }
    } catch (err) {
      console.error("Scan error:", err);
    } finally {
      setIsScanning(false);
    }
  };

  // IF NOT AUTHENTICATED: SHOW MANDATORY LOGIN / SIGNUP SCREEN ONLY
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-slate-950 flex flex-col justify-center items-center p-6 font-sans">
        <div className="max-w-md w-full bg-slate-900 border border-slate-800 rounded-3xl p-8 space-y-6 shadow-2xl">
          <div className="text-center space-y-2">
            <h1 className="text-3xl font-black bg-gradient-to-r from-sky-400 via-blue-500 to-indigo-400 bg-clip-text text-transparent">
              JobPilot Engine
            </h1>
            <p className="text-xs text-slate-400 font-medium">
              Secure Login Required to Access Job Scanner & Application Engine
            </p>
          </div>

          {/* Auth Tab Switcher */}
          <div className="flex bg-slate-950 p-1.5 rounded-xl border border-slate-800">
            <button
              onClick={() => setAuthMode('login')}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition ${
                authMode === 'login' ? 'bg-blue-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Sign In
            </button>
            <button
              onClick={() => setAuthMode('signup')}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition ${
                authMode === 'signup' ? 'bg-blue-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Create Account
            </button>
          </div>

          {authError && (
            <div className="bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs p-3 rounded-xl">
              {authError}
            </div>
          )}

          <form onSubmit={handleAuthSubmit} className="space-y-4 text-xs">
            {authMode === 'signup' && (
              <div>
                <label className="block text-slate-400 font-medium mb-1">Full Name</label>
                <input
                  type="text"
                  required
                  placeholder="John Doe"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-slate-100 focus:outline-none focus:border-blue-500"
                />
              </div>
            )}

            <div>
              <label className="block text-slate-400 font-medium mb-1">Email Address</label>
              <input
                type="email"
                required
                placeholder="candidate@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-slate-100 focus:outline-none focus:border-blue-500"
              />
            </div>

            <div>
              <label className="block text-slate-400 font-medium mb-1">Password</label>
              <input
                type="password"
                required
                placeholder="••••••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-slate-100 focus:outline-none focus:border-blue-500"
              />
            </div>

            <button
              type="submit"
              disabled={authLoading}
              className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:opacity-95 text-white font-bold py-3.5 rounded-xl shadow-lg shadow-blue-600/30 text-sm transition"
            >
              {authLoading ? 'Authenticating...' : authMode === 'login' ? 'Sign In to JobPilot' : 'Create Candidate Account'}
            </button>
          </form>
        </div>
      </div>
    );
  }

  // MAIN AUTHENTICATED DASHBOARD (ZERO DUMMY DATA)
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6 md:p-10 max-w-7xl mx-auto space-y-8 font-sans">
      {/* Top Header & User Banner */}
      <header className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-slate-800 pb-6 gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-black tracking-tight bg-gradient-to-r from-sky-400 via-blue-500 to-indigo-400 bg-clip-text text-transparent">
              JobPilot Engine
            </h1>
            <span className="bg-emerald-500/10 text-emerald-400 text-xs font-bold px-2.5 py-1 rounded-md border border-emerald-500/20">
              ● Supabase Auth Active
            </span>
          </div>
          <p className="text-slate-400 text-xs mt-1 font-medium">
            Personal AI Job Acquisition Engine — Verified Facts & Source-Aware Automation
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
            onClick={handleLogout}
            className="text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-300 px-3 py-1.5 rounded-lg border border-slate-700 transition"
          >
            Sign Out
          </button>
        </div>
      </header>

      {/* Main Tab Navigation */}
      <nav className="flex flex-wrap gap-2 border-b border-slate-800/80 pb-3">
        {[
          { key: 'onboarding', label: '1. Master Resume & Facts', icon: '📄', count: verifiedFacts.length },
          { key: 'platforms', label: '2. Connected Platforms', icon: '🔌', count: connectedPlatforms.length },
          { key: 'scanner', label: '3. Scan & Auto-Apply Engine', icon: '⚡' },
          { key: 'feed', label: '4. Applications Ledger', icon: '📊', count: applications.length },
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
            {tab.count !== undefined && tab.count > 0 && (
              <span className="ml-1 bg-slate-800 text-slate-300 px-1.5 py-0.5 rounded text-[10px]">
                {tab.count}
              </span>
            )}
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
                Upload your latest resume file. Our parser extracts your real skills, experience, and education into verified candidate facts.
              </p>
            </div>

            {/* Drag & Drop File Upload Box */}
            <div className="border-2 border-dashed border-slate-700 hover:border-blue-500 bg-slate-950/60 rounded-xl p-8 text-center space-y-3 transition">
              <div className="text-4xl">📥</div>
              <div>
                <p className="text-sm font-semibold text-slate-200">
                  Select your PDF or DOCX master resume file
                </p>
                <p className="text-xs text-slate-500 mt-1">Parsed facts will strictly back all generated tailored resumes</p>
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

            {/* Verified Facts Preview (Zero Dummy Data) */}
            <div className="space-y-3">
              <h3 className="text-sm font-bold text-slate-300 flex items-center gap-2">
                <span>Extracted Verified Facts</span>
                <span className="bg-emerald-500/10 text-emerald-400 text-[10px] font-bold px-2 py-0.5 rounded-md border border-emerald-500/20">
                  {verifiedFacts.length} Claims
                </span>
              </h3>

              {verifiedFacts.length === 0 ? (
                <div className="bg-slate-950 p-6 rounded-xl border border-slate-800 text-center text-xs text-slate-500">
                  No resume uploaded yet. Select your resume file above to extract verified candidate claims.
                </div>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {verifiedFacts.map((fact) => (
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
              )}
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
              <p className="text-slate-400 text-xs mt-1">Manage your platform accounts and session credentials.</p>
            </div>
            <button
              onClick={() => setShowCredModal(true)}
              className="bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs px-4 py-2 rounded-lg transition shadow"
            >
              + Connect New Platform
            </button>
          </div>

          {connectedPlatforms.length === 0 ? (
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8 text-center space-y-3 text-slate-400">
              <p className="text-sm font-semibold text-slate-300">No platforms connected yet.</p>
              <p className="text-xs text-slate-500">Click "+ Connect New Platform" to add Naukri, LinkedIn, or Direct ATS credentials.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {connectedPlatforms.map((plat) => (
                <div key={plat.id} className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4 shadow-sm">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-bold text-slate-200 text-base capitalize">{plat.platform_name}</h3>
                      <p className="text-xs text-slate-500 mt-0.5">User: {plat.username_or_email}</p>
                    </div>
                    <span className="bg-emerald-500/10 text-emerald-400 text-[10px] font-bold px-2 py-1 rounded border border-emerald-500/20">
                      ACTIVE
                    </span>
                  </div>
                  <div className="text-xs text-slate-400">
                    <p>Connected: <span className="text-slate-200">{plat.last_connected_at?.split('T')[0] || 'Today'}</span></p>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Modal for Platform Credentials */}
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
                      value={credUsername}
                      onChange={(e) => setCredUsername(e.target.value)}
                      className="w-full bg-slate-950 border border-slate-700 rounded-lg p-2.5 text-slate-200"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">Password or Auth Cookie (Encrypted Storage)</label>
                    <input
                      type="password"
                      placeholder="••••••••••••"
                      value={credToken}
                      onChange={(e) => setCredToken(e.target.value)}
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
                    Save Connection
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
                Scans openings across connected platforms, calculates real compatibility match against your resume claims, and auto-applies.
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
                <p className="text-[11px] text-slate-500">Only jobs scoring ≥ {minMatchScore}% match will be qualified for application.</p>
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
                  {isScanning ? '⚡ Running Scanner...' : '⚡ Trigger Real Scan & Apply'}
                </button>
              </div>
            </div>

            {/* Real Scan Results Panel */}
            {scanResult && (
              <div className="bg-slate-950 border border-emerald-500/30 rounded-xl p-5 space-y-4">
                <div className="flex justify-between items-center border-b border-slate-800 pb-3">
                  <h3 className="font-bold text-emerald-400 text-sm flex items-center gap-2">
                    <span>✓ Real Execution Complete</span>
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

          {applications.length === 0 ? (
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8 text-center space-y-3 text-slate-400">
              <p className="text-sm font-semibold text-slate-300">No applications submitted yet.</p>
              <p className="text-xs text-slate-500">Upload your master resume and run the scanner to discover matching openings.</p>
            </div>
          ) : (
            <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-950 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
                  <tr>
                    <th className="p-4">Job Title & Company</th>
                    <th className="p-4">Platform</th>
                    <th className="p-4">Match Score</th>
                    <th className="p-4">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {applications.map((app) => (
                    <tr key={app.id} className="hover:bg-slate-800/40 transition">
                      <td className="p-4">
                        <p className="font-bold text-slate-100">{app.job_title || 'Software Engineer'}</p>
                        <p className="text-[11px] text-slate-400">{app.company_name || app.source}</p>
                      </td>
                      <td className="p-4 uppercase font-semibold text-slate-300">{app.source}</td>
                      <td className="p-4">
                        <span className="bg-blue-500/10 text-blue-400 font-bold px-2 py-1 rounded border border-blue-500/20">
                          {app.match_score}%
                        </span>
                      </td>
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
          )}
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

          {humanTasks.length === 0 ? (
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8 text-center space-y-3 text-slate-400">
              <p className="text-sm font-semibold text-slate-300">No pending human approval tasks.</p>
              <p className="text-xs text-slate-500">All submissions are up to date.</p>
            </div>
          ) : (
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
          )}
        </div>
      )}
    </div>
  );
}
