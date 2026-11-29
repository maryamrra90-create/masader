-- D-30: recorded cost is booked in full (it was capped at the reservation); cache writes are counted;
-- what was booked against the budget and any part the cap did not allow are kept per call.
ALTER TABLE ai_calls ADD COLUMN IF NOT EXISTS cache_write_tokens int NOT NULL DEFAULT 0;
ALTER TABLE ai_calls ADD COLUMN IF NOT EXISTS booked_usd numeric(8,5) NOT NULL DEFAULT 0;
ALTER TABLE ai_calls ADD COLUMN IF NOT EXISTS overrun_usd numeric(8,5) NOT NULL DEFAULT 0;
