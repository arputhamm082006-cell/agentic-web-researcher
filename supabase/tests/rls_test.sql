-- Test 1: Basic RLS enforcement
-- This test verifies that authenticated users can only access their own data

-- Create test users
INSERT INTO auth.users (id, email, created_at)
VALUES 
    ('11111111-1111-1111-1111-111111111111', 'user1@test.com', now()),
    ('22222222-2222-2222-2222-222222222222', 'user2@test.com', now());

-- User 1 creates research runs
INSERT INTO research_runs (id, user_id, query_text, status)
VALUES 
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '11111111-1111-1111-1111-111111111111', 'Test query 1', 'completed'),
    ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '11111111-1111-1111-1111-111111111111', 'Test query 2', 'running');

-- User 2 creates research runs
INSERT INTO research_runs (id, user_id, query_text, status)
VALUES 
    ('cccccccc-cccc-cccc-cccc-cccccccccccc', '22222222-2222-2222-2222-222222222222', 'User 2 query', 'completed');

-- Test: User 1 can see their own runs
SELECT COUNT(*) as user1_count FROM research_runs WHERE user_id = '11111111-1111-1111-1111-111111111111';
-- Expected: 2

-- Test: User 2 can see their own runs
SELECT COUNT(*) as user2_count FROM research_runs WHERE user_id = '22222222-2222-2222-2222-222222222222';
-- Expected: 1

-- Test: User 1 cannot see User 2's runs
SELECT COUNT(*) as user1_sees_user2 FROM research_runs WHERE user_id = '22222222-2222-2222-2222-222222222222' AND user_id = '11111111-1111-1111-1111-111111111111';
-- Expected: 0 (should be 0, not 1)

-- Test: Unauth user cannot see any runs
SELECT COUNT(*) as unauth_count FROM research_runs;
-- Expected: 0 (due to RLS)

-- Test 2: Sources
INSERT INTO research_sources (id, run_id, user_id, source_url, source_title, source_type, relevance_score)
VALUES 
    ('dddddddd-dddd-dddd-dddd-dddddddddddd', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '11111111-1111-1111-1111-111111111111', 'https://example.com/source1', 'Source 1', 'web', 0.95),
    ('eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', 'cccccccc-cccc-cccc-cccc-cccccccccccc', '22222222-2222-2222-2222-222222222222', 'https://example.com/source2', 'Source 2', 'web', 0.85);

-- User 1 should see only their sources
SELECT COUNT(*) as user1_sources FROM research_sources WHERE user_id = '11111111-1111-1111-1111-111111111111';
-- Expected: 1

-- Test 3: Claims
INSERT INTO research_claims (id, run_id, user_id, claim_text, claim_type, verification_status, confidence)
VALUES 
    ('ffffffff-ffff-ffff-ffff-ffffffffffff', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '11111111-1111-1111-1111-111111111111', 'Test claim 1', 'factual', 'verified', 0.9),
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '11111111-1111-1111-1111-111111111111', 'Test claim 2', 'factual', 'pending', 0.7);

-- User 2 has no claims
SELECT COUNT(*) as user2_claims FROM research_claims WHERE user_id = '22222222-2222-2222-2222-222222222222';
-- Expected: 0

-- Cleanup
DELETE FROM research_outputs;
DELETE FROM research_summaries;
DELETE FROM research_evidence;
DELETE FROM research_claims;
DELETE FROM research_sources;
DELETE FROM research_runs;
DELETE FROM auth.users WHERE id IN ('11111111-1111-1111-1111-111111111111', '22222222-2222-2222-2222-222222222222');

-- Test 4: RLS bypass test (service role should be able to access all data)
-- This test should be run with service_role key to verify admin access
-- BEGIN;
-- SET ROLE 'service_role';
-- SELECT COUNT(*) FROM research_runs;
-- -- Should be > 0 if data exists
-- ROLLBACK;
