import { createClient } from '@supabase/supabase-js';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || 'https://zqcvezvojruibpeatljw.supabase.co';
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InpxY3ZlenZvanJ1aWJwZWF0bGp3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODY3NDE4MTMsImV4cCI6MjEwMjMxNzgxM30.srZmTLxJYIOyBQ9V_8YBQHhXhLXN60qgZUg48xePIqo';

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
