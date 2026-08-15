import { NextRequest, NextResponse } from 'next/server';
import { supabase } from '@/lib/supabaseClient';

const inMemoryCreds: Record<string, any[]> = {};

export async function GET(req: NextRequest) {
  try {
    const { searchParams } = new URL(req.url);
    const userId = searchParams.get('user_id') || 'default_user';

    try {
      const { data, error } = await supabase
        .from('platform_credentials')
        .select('*')
        .eq('user_id', userId);

      if (!error && data && data.length > 0) {
        return NextResponse.json(data);
      }
    } catch (e) {
      console.warn("Supabase fetch creds warning:", e);
    }

    return NextResponse.json(inMemoryCreds[userId] || []);
  } catch (err: any) {
    return NextResponse.json({ detail: err.message || 'Failed to fetch credentials' }, { status: 500 });
  }
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { user_id, platform_name, username_or_email, auth_token_or_cookie } = body;

    if (!user_id || !platform_name) {
      return NextResponse.json({ detail: 'Missing required user_id or platform_name' }, { status: 400 });
    }

    const newCred = {
      id: `cred_${Date.now()}`,
      user_id,
      platform_name,
      username_or_email: username_or_email || 'user@example.com',
      auth_token_or_cookie: auth_token_or_cookie || '',
      is_active: true,
      last_connected_at: new Date().toISOString()
    };

    if (!inMemoryCreds[user_id]) {
      inMemoryCreds[user_id] = [];
    }
    inMemoryCreds[user_id] = [
      ...inMemoryCreds[user_id].filter(c => c.platform_name !== platform_name),
      newCred
    ];

    try {
      await supabase.from('platform_credentials').insert([newCred]);
    } catch (dbErr) {
      console.warn("Supabase insert cred warning:", dbErr);
    }

    return NextResponse.json({
      status: 'success',
      credential: newCred,
      all_credentials: inMemoryCreds[user_id]
    });
  } catch (err: any) {
    return NextResponse.json({ detail: err.message || 'Failed to save credentials' }, { status: 500 });
  }
}
