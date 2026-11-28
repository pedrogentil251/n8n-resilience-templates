BEGIN;
CREATE TABLE IF NOT EXISTS n8n_dead_letter_queue (id BIGSERIAL PRIMARY KEY, workflow_id VARCHAR(128) NOT NULL, execution_id VARCHAR(128) NOT NULL, payload_json JSONB NOT NULL, error_code VARCHAR(32) NOT NULL, error_message TEXT NOT NULL, retry_count INTEGER NOT NULL DEFAULT 0, status VARCHAR(24) NOT NULL DEFAULT 'PENDING_REPLAY', created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), replayed_at TIMESTAMPTZ NULL);
CREATE INDEX IF NOT EXISTS idx_dlq_status_created ON n8n_dead_letter_queue (status, created_at DESC);
COMMIT;
