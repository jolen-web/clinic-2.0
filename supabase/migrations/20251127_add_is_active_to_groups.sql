-- Add is_active column to groups table for soft delete
ALTER TABLE IF EXISTS public.groups ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE;

-- Create index for better query performance on active groups
CREATE INDEX IF NOT EXISTS idx_groups_is_active ON public.groups(is_active);

-- Optional: Add is_active to group_submissions if we want to granularly soft-delete submissions
-- For now, we'll rely on the group's status, but adding the column doesn't hurt for future use
ALTER TABLE IF EXISTS public.group_submissions ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE;
