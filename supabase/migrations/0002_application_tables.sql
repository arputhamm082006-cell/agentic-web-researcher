-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Research runs table
CREATE TABLE IF NOT EXISTS research_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    query_text TEXT NOT NULL,
    query_context JSONB,
    status TEXT NOT NULL DEFAULT 'pending',
    priority INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    CONSTRAINT research_runs_status_check CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled'))
);

CREATE INDEX IF NOT EXISTS idx_research_runs_user_id ON research_runs(user_id);
CREATE INDEX IF NOT EXISTS idx_research_runs_status ON research_runs(status);
CREATE INDEX IF NOT EXISTS idx_research_runs_created_at ON research_runs(created_at DESC);

-- Research sources table
CREATE TABLE IF NOT EXISTS research_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID NOT NULL REFERENCES research_runs(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    source_url TEXT NOT NULL,
    source_title TEXT,
    source_type TEXT NOT NULL DEFAULT 'web',
    content_hash TEXT,
    extracted_content TEXT,
    metadata JSONB,
    relevance_score DECIMAL(5, 4) NOT NULL DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT research_sources_url_unique UNIQUE (run_id, source_url),
    CONSTRAINT research_sources_type_check CHECK (source_type IN ('web', 'pdf', 'document', 'api'))
);

CREATE INDEX IF NOT EXISTS idx_research_sources_run_id ON research_sources(run_id);
CREATE INDEX IF NOT EXISTS idx_research_sources_user_id ON research_sources(user_id);
CREATE INDEX IF NOT EXISTS idx_research_sources_relevance ON research_sources(relevance_score DESC);
CREATE INDEX IF NOT EXISTS idx_research_sources_content_trgm ON research_sources USING gin (source_title gin_trgm_ops);

-- Research claims table
CREATE TABLE IF NOT EXISTS research_claims (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID NOT NULL REFERENCES research_runs(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    claim_text TEXT NOT NULL,
    claim_type TEXT NOT NULL DEFAULT 'factual',
    evidence JSONB,
    verification_status TEXT NOT NULL DEFAULT 'pending',
    verification_notes TEXT,
    confidence DECIMAL(5, 4) NOT NULL DEFAULT 0.0,
    contradiction_ids UUID[],
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT research_claims_type_check CHECK (claim_type IN ('factual', 'statistical', 'analytical', 'quoted')),
    CONSTRAINT research_claims_verification_check CHECK (verification_status IN ('pending', 'verified', 'contradicted', 'unsupported', 'partially_verified'))
);

CREATE INDEX IF NOT EXISTS idx_research_claims_run_id ON research_claims(run_id);
CREATE INDEX IF NOT EXISTS idx_research_claims_user_id ON research_claims(user_id);
CREATE INDEX IF NOT EXISTS idx_research_claims_verification ON research_claims(verification_status);
CREATE INDEX IF NOT EXISTS idx_research_claims_confidence ON research_claims(confidence DESC);

-- Research evidence table
CREATE TABLE IF NOT EXISTS research_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID NOT NULL REFERENCES research_runs(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    source_id UUID NOT NULL REFERENCES research_sources(id) ON DELETE CASCADE,
    claim_id UUID REFERENCES research_claims(id) ON DELETE SET NULL,
    evidence_text TEXT NOT NULL,
    evidence_type TEXT NOT NULL DEFAULT 'quote',
    start_offset INTEGER,
    end_offset INTEGER,
    relevance_score DECIMAL(5, 4) NOT NULL DEFAULT 0.0,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT research_evidence_type_check CHECK (evidence_type IN ('quote', 'paraphrase', 'summary', 'reference'))
);

CREATE INDEX IF NOT EXISTS idx_research_evidence_run_id ON research_evidence(run_id);
CREATE INDEX IF NOT EXISTS idx_research_evidence_source_id ON research_evidence(source_id);
CREATE INDEX IF NOT EXISTS idx_research_evidence_claim_id ON research_evidence(claim_id);

-- Research summaries table
CREATE TABLE IF NOT EXISTS research_summaries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID NOT NULL REFERENCES research_runs(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    summary_title TEXT NOT NULL,
    summary_text TEXT NOT NULL,
    summary_type TEXT NOT NULL DEFAULT 'executive',
    word_count INTEGER,
    token_count INTEGER,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT research_summaries_type_check CHECK (summary_type IN ('executive', 'detailed', 'bullets', 'technical')),
    CONSTRAINT research_summaries_one_per_type_per_run UNIQUE (run_id, summary_type)
);

CREATE INDEX IF NOT EXISTS idx_research_summaries_run_id ON research_summaries(run_id);
CREATE INDEX IF NOT EXISTS idx_research_summaries_user_id ON research_summaries(user_id);

-- Research outputs table
CREATE TABLE IF NOT EXISTS research_outputs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID NOT NULL REFERENCES research_runs(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    output_type TEXT NOT NULL DEFAULT 'markdown',
    output_content TEXT NOT NULL,
    output_metadata JSONB,
    file_path TEXT,
    file_size INTEGER,
    mime_type TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT research_outputs_type_check CHECK (output_type IN ('markdown', 'html', 'pdf', 'json', 'txt')),
    CONSTRAINT research_outputs_one_per_type_per_run UNIQUE (run_id, output_type)
);

CREATE INDEX IF NOT EXISTS idx_research_outputs_run_id ON research_outputs(run_id);
CREATE INDEX IF NOT EXISTS idx_research_outputs_user_id ON research_outputs(user_id);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers for updated_at
DROP TRIGGER IF EXISTS update_research_runs_updated_at ON research_runs;
CREATE TRIGGER update_research_runs_updated_at
    BEFORE UPDATE ON research_runs
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_research_sources_updated_at ON research_sources;
CREATE TRIGGER update_research_sources_updated_at
    BEFORE UPDATE ON research_sources
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_research_claims_updated_at ON research_claims;
CREATE TRIGGER update_research_claims_updated_at
    BEFORE UPDATE ON research_claims
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_research_summaries_updated_at ON research_summaries;
CREATE TRIGGER update_research_summaries_updated_at
    BEFORE UPDATE ON research_summaries
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Row Level Security
ALTER TABLE research_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE research_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE research_claims ENABLE ROW LEVEL SECURITY;
ALTER TABLE research_evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE research_summaries ENABLE ROW LEVEL SECURITY;
ALTER TABLE research_outputs ENABLE ROW LEVEL SECURITY;

-- RLS Policies: Users can only access their own data
CREATE POLICY research_runs_user_isolation ON research_runs
    FOR ALL
    USING (auth.uid() = user_id);

CREATE POLICY research_sources_user_isolation ON research_sources
    FOR ALL
    USING (auth.uid() = user_id);

CREATE POLICY research_claims_user_isolation ON research_claims
    FOR ALL
    USING (auth.uid() = user_id);

CREATE POLICY research_evidence_user_isolation ON research_evidence
    FOR ALL
    USING (auth.uid() = user_id);

CREATE POLICY research_summaries_user_isolation ON research_summaries
    FOR ALL
    USING (auth.uid() = user_id);

CREATE POLICY research_outputs_user_isolation ON research_outputs
    FOR ALL
    USING (auth.uid() = user_id);

-- Full-text search vector for research claims (optional, for advanced search)
ALTER TABLE research_claims ADD COLUMN IF NOT EXISTS search_vector tsvector;

CREATE INDEX IF NOT EXISTS idx_research_claims_search ON research_claims USING gin(search_vector);

-- Function to update search vector
CREATE OR REPLACE FUNCTION update_claim_search_vector()
RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector = to_tsvector('english', coalesce(NEW.claim_text, ''));
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_update_claim_search ON research_claims;
CREATE TRIGGER trigger_update_claim_search
    BEFORE INSERT OR UPDATE ON research_claims
    FOR EACH ROW
    EXECUTE FUNCTION update_claim_search_vector();
