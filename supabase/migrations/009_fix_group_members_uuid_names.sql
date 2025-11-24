-- Fix group members with UUID names by populating with actual student names from students table
-- This updates group_members.member_name to use first_name and last_name from students table

-- Update records where member_name is a UUID by matching it to student IDs
UPDATE public.group_members gm
SET member_name = TRIM(COALESCE(s.first_name || ' ' || s.last_name, s.campus_id, gm.member_name))
FROM public.students s
WHERE gm.member_name::text = s.id::text
  AND (gm.member_name ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$');

-- Also update records where student_id is populated and member_name is still a UUID
UPDATE public.group_members gm
SET member_name = TRIM(COALESCE(s.first_name || ' ' || s.last_name, s.campus_id, gm.member_name))
FROM public.students s
WHERE gm.student_id::text = s.id::text
  AND (gm.member_name ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
       OR gm.member_name IS NULL
       OR gm.member_name = '');
