-- Create group_members table for tracking group members and their contributions
CREATE TABLE IF NOT EXISTS public.group_members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID NOT NULL REFERENCES public.groups(id) ON DELETE CASCADE,
    member_name VARCHAR(255) NOT NULL,
    student_id VARCHAR(50),
    contribution_percentage INT DEFAULT 0,
    role VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_group_members_group_id ON public.group_members(group_id);

-- Add missing columns if they don't exist
ALTER TABLE IF EXISTS public.group_members ADD COLUMN IF NOT EXISTS student_id VARCHAR(50);
ALTER TABLE IF EXISTS public.group_members ADD COLUMN IF NOT EXISTS contribution_percentage INT DEFAULT 0;
ALTER TABLE IF EXISTS public.group_members ADD COLUMN IF NOT EXISTS role VARCHAR(100);
ALTER TABLE IF EXISTS public.group_members ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ DEFAULT NOW();
ALTER TABLE IF EXISTS public.group_members ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT NOW();

-- Create index on student_id if the column exists
CREATE INDEX IF NOT EXISTS idx_group_members_student_id ON public.group_members(student_id);
