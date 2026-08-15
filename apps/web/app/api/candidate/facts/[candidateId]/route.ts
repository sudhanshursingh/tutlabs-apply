import { NextRequest, NextResponse } from 'next/server';
import { supabase } from '@/lib/supabaseClient';

export async function GET(
  req: NextRequest,
  { params }: { params: { candidateId: string } }
) {
  try {
    const { candidateId } = params;

    try {
      const { data, error } = await supabase
        .from('candidate_facts')
        .select('*')
        .eq('candidate_id', candidateId);

      if (!error && data) {
        return NextResponse.json(data);
      }
    } catch (e) {
      console.warn("Supabase facts fetch warning:", e);
    }

    return NextResponse.json([]);
  } catch (err: any) {
    return NextResponse.json({ detail: err.message || 'Failed to fetch candidate facts' }, { status: 500 });
  }
}
