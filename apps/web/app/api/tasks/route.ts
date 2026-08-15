import { NextRequest, NextResponse } from 'next/server';
import { supabase } from '@/lib/supabaseClient';

export async function GET(req: NextRequest) {
  try {
    const { searchParams } = new URL(req.url);
    const candidateId = searchParams.get('candidate_id');

    try {
      let query = supabase.from('human_tasks').select('*');
      if (candidateId) {
        query = query.eq('candidate_id', candidateId);
      }
      const { data, error } = await query;
      if (!error && data) {
        return NextResponse.json(data);
      }
    } catch (e) {
      console.warn("Supabase tasks fetch warning:", e);
    }

    return NextResponse.json([]);
  } catch (err: any) {
    return NextResponse.json({ detail: err.message || 'Failed to fetch human tasks' }, { status: 500 });
  }
}
