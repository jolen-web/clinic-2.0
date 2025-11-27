CREATE TABLE IF NOT EXISTS public.group_submissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID REFERENCES public.groups(id) ON DELETE CASCADE,
    stage_number INTEGER NOT NULL,
    submission_status TEXT DEFAULT 'pending',
    submitted_at TIMESTAMPTZ DEFAULT NOW(),
    file_path TEXT,
    file_name TEXT,
    notes TEXT,
    presentation_link TEXT,
    presentation_file TEXT,
    is_active BOOLEAN DEFAULT TRUE
);
