-- Add missing columns to group_submissions table
ALTER TABLE IF EXISTS group_submissions
ADD COLUMN IF NOT EXISTS stage_number INTEGER,
ADD COLUMN IF NOT EXISTS summary_markdown TEXT,
ADD COLUMN IF NOT EXISTS content TEXT,
ADD COLUMN IF NOT EXISTS presentation_link TEXT,
ADD COLUMN IF NOT EXISTS file_path TEXT,
ADD COLUMN IF NOT EXISTS file_name TEXT,
ADD COLUMN IF NOT EXISTS file_size INTEGER,
ADD COLUMN IF NOT EXISTS file_mime_type TEXT;
