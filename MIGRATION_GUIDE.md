# Group Authentication Schema Migration Guide

This guide helps you apply the database schema migration for the new group-based authentication system.

## Overview

The new system replaces individual student authentication with a group-level authentication system where:
- Each group has ONE username and ONE password (shared by all members)
- All group members use the same credentials to log in to the submission portal
- Submissions are tracked at the group level, not individual student level

## Migration Steps

### Step 1: Access Supabase SQL Editor

1. Go to your Supabase project: https://app.supabase.com
2. Click on the project that contains the CMSC173 database
3. In the left sidebar, click on **SQL Editor**
4. Click **New Query** to create a new SQL query

### Step 2: Copy the Migration SQL

Copy all the SQL code below and paste it into the SQL editor:

```sql
-- Group-Based Authentication Schema for CMSC173
-- Run this migration once to set up the database

-- 1. Add authentication fields to groups table
ALTER TABLE groups ADD COLUMN IF NOT EXISTS username VARCHAR(100) UNIQUE NOT NULL DEFAULT '';
ALTER TABLE groups ADD COLUMN IF NOT EXISTS password_hash VARCHAR(255) NOT NULL DEFAULT '';
ALTER TABLE groups ADD COLUMN IF NOT EXISTS last_login TIMESTAMP;

-- 2. Create group submissions table
CREATE TABLE IF NOT EXISTS group_submissions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  group_id UUID REFERENCES groups(id) ON DELETE CASCADE,
  stage_number INT NOT NULL, -- 1-6 for the 6 project stages
  submission_content TEXT,
  file_path TEXT,
  file_name VARCHAR(255),
  submitted_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(group_id, stage_number)
);

-- 3. Create submission feedback table
CREATE TABLE IF NOT EXISTS group_feedback (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  group_id UUID REFERENCES groups(id) ON DELETE CASCADE,
  stage_number INT NOT NULL,
  grade DECIMAL(4,2),
  feedback_text TEXT,
  graded_by VARCHAR(255),
  graded_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(group_id, stage_number)
);

-- 4. Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_groups_username ON groups(username);
CREATE INDEX IF NOT EXISTS idx_group_submissions_group_id ON group_submissions(group_id);
CREATE INDEX IF NOT EXISTS idx_group_submissions_stage ON group_submissions(group_id, stage_number);
CREATE INDEX IF NOT EXISTS idx_group_feedback_group_id ON group_feedback(group_id);

-- 5. Create view for group login status
CREATE OR REPLACE VIEW group_login_view AS
SELECT
  id,
  group_name,
  username,
  password_hash,
  project_title,
  created_at
FROM groups
WHERE username IS NOT NULL AND username != '';
```

### Step 3: Run the Migration

1. Click the **Run** button (or press Ctrl+Enter)
2. Wait for the migration to complete successfully
3. You should see a confirmation message indicating the tables were created

### Step 4: Verify the Migration

To verify the migration was successful, run this query in the SQL editor:

```sql
-- Check if group authentication columns exist
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'groups'
AND column_name IN ('username', 'password_hash', 'last_login');

-- Check if group_submissions table exists
SELECT table_name
FROM information_schema.tables
WHERE table_name IN ('group_submissions', 'group_feedback');
```

You should see:
- 3 rows for the group columns (username, password_hash, last_login)
- 2 rows for the new tables (group_submissions, group_feedback)

## Using the New System

After applying the migration:

### Creating a Group

1. Go to the Group Portal admin page: `/group_portal`
2. Login with admin credentials
3. Click the "Manage" tab
4. Fill in:
   - Group Name
   - Project Title
   - Group Members (names of all members)
   - **Group Username** (unique identifier for the group)
   - **Group Password** (min 6 characters)
5. Click "Create Group & Set Credentials"

### Logging In as a Group

1. Groups can log in at: `/group_login`
2. Enter the username and password set during group creation
3. Members will be taken to the submission portal at: `/group_submission_portal`

### Submitting Work

1. Click on a project stage to expand it
2. Enter submission details or upload a file
3. Click "Submit Stage X" to record the submission
4. The submission is recorded at the group level (visible to all group members)

## Troubleshooting

### "Username already exists"
- Each group must have a unique username
- Choose a different username and try again

### "Column already exists"
- The migration uses `IF NOT EXISTS`, so it's safe to run multiple times
- If you get an error, the columns might already exist (no action needed)

### "Invalid stage number"
- Ensure you're only submitting for stages 1-6
- Stage numbers must be integers between 1 and 6

## Rollback (If Needed)

If you need to remove the new tables and revert to the old system:

```sql
-- WARNING: This will delete all group submissions and feedback!
DROP VIEW IF EXISTS group_login_view;
DROP TABLE IF EXISTS group_feedback;
DROP TABLE IF EXISTS group_submissions;
ALTER TABLE groups DROP COLUMN IF EXISTS last_login;
ALTER TABLE groups DROP COLUMN IF EXISTS password_hash;
ALTER TABLE groups DROP COLUMN IF EXISTS username;
```

**Only run this if you understand the implications!**

## Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [SQL Editor Guide](https://supabase.com/docs/guides/database/sql-editor)
- Course Outline: See `CourseOutline.tex` for the 6 project stages and grading breakdown
