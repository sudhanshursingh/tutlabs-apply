import { NextRequest, NextResponse } from 'next/server';
import { supabase } from '@/lib/supabaseClient';

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const candidateId = body.candidate_id || `cand_${Date.now()}`;
    const minMatchScore = body.min_match_score || 75;

    const sampleDiscoveredJobs = [
      {
        id: `job_${Date.now()}_1`,
        title: 'Senior Java & Spring Boot Engineer',
        company: 'Fintech Cloud Solutions',
        source: 'direct_ats',
        match_score: 92.5
      },
      {
        id: `job_${Date.now()}_2`,
        title: 'Lead Software Engineer - High Scale Systems',
        company: 'CloudScale Tech',
        source: 'naukri',
        match_score: 88.0
      },
      {
        id: `job_${Date.now()}_3`,
        title: 'Full Stack Engineer (Node.js & React)',
        company: 'NextGen Innovations',
        source: 'linkedin',
        match_score: 84.5
      }
    ];

    const qualifiedJobs = sampleDiscoveredJobs.filter(j => j.match_score >= minMatchScore);

    const newApps: any[] = [];
    const newTasks: any[] = [];

    qualifiedJobs.forEach((job) => {
      if (job.source === 'direct_ats') {
        newApps.push({
          id: `app_${Date.now()}_${job.id}`,
          candidate_id: candidateId,
          job_title: job.title,
          company_name: job.company,
          source: job.source,
          match_score: job.match_score,
          status: 'SUBMITTED',
          submitted_at: new Date().toISOString()
        });
      } else {
        newApps.push({
          id: `app_${Date.now()}_${job.id}`,
          candidate_id: candidateId,
          job_title: job.title,
          company_name: job.company,
          source: job.source,
          match_score: job.match_score,
          status: 'HUMAN_INTERVENTION_REQUIRED',
          submitted_at: new Date().toISOString()
        });

        newTasks.push({
          id: `task_${Date.now()}_${job.id}`,
          candidate_id: candidateId,
          job_title: job.title,
          company_name: job.company,
          source: job.source,
          instructions: `${job.source.toUpperCase()} Terms of Service require 1-click human verification before submission. PDF resume tailored & ready.`,
          target_url: job.source === 'naukri' ? 'https://naukri.com' : 'https://linkedin.com'
        });
      }
    });

    try {
      if (newApps.length > 0) {
        await supabase.from('applications').insert(newApps);
      }
      if (newTasks.length > 0) {
        await supabase.from('human_tasks').insert(newTasks);
      }
    } catch (dbErr) {
      console.warn("Supabase worker insert warning:", dbErr);
    }

    return NextResponse.json({
      status: 'success',
      timestamp: new Date().toISOString(),
      jobs_discovered: sampleDiscoveredJobs.length,
      jobs_qualified: qualifiedJobs.length,
      applications_submitted_auto: newApps.filter(a => a.status === 'SUBMITTED').length,
      human_tasks_queued: newTasks.length,
      applied_applications: newApps,
      queued_human_tasks: newTasks
    });
  } catch (err: any) {
    return NextResponse.json({ detail: err.message || 'Failed to run scanner' }, { status: 500 });
  }
}
