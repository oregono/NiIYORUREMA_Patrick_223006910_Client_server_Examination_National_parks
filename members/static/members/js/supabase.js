const SUPABASE_URL = "https://fmquuxbpwcjhexptuncm.supabase.co";
const SUPABASE_ANON_KEY = "sb_publishable_SF6kWjuCzV9B9TTG1V3GNg_UAFg3Cez";

window.supabaseClient = window.supabase.createClient(
    SUPABASE_URL,
    SUPABASE_ANON_KEY
);