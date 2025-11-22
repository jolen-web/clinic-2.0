-- Create submission_scores table to track admin scoring of group submissions
CREATE TABLE IF NOT EXISTS submission_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL REFERENCES group_submissions(id) ON DELETE CASCADE,
    score DECIMAL(5, 2),
    max_score DECIMAL(5, 2) DEFAULT 100,
    feedback TEXT,
    admin_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(submission_id)
);

-- Create index for faster lookups
CREATE INDEX idx_submission_scores_submission_id ON submission_scores(submission_id);
CREATE INDEX idx_submission_scores_created_at ON submission_scores(created_at);

-- Enable RLS
ALTER TABLE submission_scores ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Only admin can read submission scores
CREATE POLICY "Admin can read all submission scores"
    ON submission_scores FOR SELECT
    USING (auth.jwt() ->> 'role' = 'admin' OR auth.jwt() ->> 'email' LIKE '%admin%');

-- RLS Policy: Only admin can insert submission scores
CREATE POLICY "Admin can insert submission scores"
    ON submission_scores FOR INSERT
    WITH CHECK (auth.jwt() ->> 'role' = 'admin' OR auth.jwt() ->> 'email' LIKE '%admin%');

-- RLS Policy: Only admin can update submission scores
CREATE POLICY "Admin can update submission scores"
    ON submission_scores FOR UPDATE
    USING (auth.jwt() ->> 'role' = 'admin' OR auth.jwt() ->> 'email' LIKE '%admin%')
    WITH CHECK (auth.jwt() ->> 'role' = 'admin' OR auth.jwt() ->> 'email' LIKE '%admin%');

-- Create trigger to automatically update updated_at
CREATE OR REPLACE FUNCTION update_submission_scores_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER submission_scores_updated_at_trigger
    BEFORE UPDATE ON submission_scores
    FOR EACH ROW
    EXECUTE FUNCTION update_submission_scores_updated_at();
