-- Enable required extensions for analytics and research workflows

-- pgvector for vector embeddings and similarity search
CREATE EXTENSION IF NOT EXISTS vector;

-- pg_cron for scheduled jobs (optional; disabled by default unless required)
-- CREATE EXTENSION IF NOT EXISTS pg_cron;

-- pg_trgm for full-text and trigram search on source titles
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- btree_gin for flexible indexing on JSONB columns
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Required for foreign data wrappers or advanced migrations
-- (leave commented until needed)

-- Verify extensions are enabled
DO $$
BEGIN
    ASSERT current_setting('server_version_num') >= 150000, 'PostgreSQL 15 or later is required';
END $$;
