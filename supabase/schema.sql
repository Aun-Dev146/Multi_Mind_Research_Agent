-- Supabase SQL: Run this in the Supabase SQL editor to create the reports table.

CREATE TABLE IF NOT EXISTS reports (
  id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  query      TEXT NOT NULL,
  report     TEXT NOT NULL,
  sources    JSONB DEFAULT '[]'::jsonb,
  metadata   JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Enable Row Level Security
ALTER TABLE reports ENABLE ROW LEVEL SECURITY;

-- Allow anonymous reads (for shareable links)
CREATE POLICY "Allow public read" ON reports
  FOR SELECT USING (true);

-- Allow inserts from service role / anon key
CREATE POLICY "Allow insert" ON reports
  FOR INSERT WITH CHECK (true);

-- Index for faster listing
CREATE INDEX IF NOT EXISTS idx_reports_created_at ON reports (created_at DESC);
