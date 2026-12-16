CREATE TABLE IF NOT EXISTS mandy_searches (
    kind TEXT NOT NULL CHECK (kind IN ('token', 'wallet', 'address')),
    chain TEXT NOT NULL CHECK (chain IN ('base', 'robinhood', 'elysium', 'unknown')),
    identifier TEXT NOT NULL,
    first_seen_ms INTEGER NOT NULL,
    last_seen_ms INTEGER NOT NULL,
    search_count INTEGER NOT NULL DEFAULT 1,
    last_outcome TEXT NOT NULL,
    review_status TEXT NOT NULL DEFAULT 'PENDING',
    PRIMARY KEY (kind, chain, identifier)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS mandy_search_events (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    chain TEXT NOT NULL,
    identifier TEXT NOT NULL,
    searched_reference TEXT NOT NULL,
    observed_at_ms INTEGER NOT NULL,
    outcome TEXT NOT NULL
) WITHOUT ROWID;

CREATE TRIGGER IF NOT EXISTS mandy_count_search
AFTER INSERT ON mandy_search_events
BEGIN
    INSERT INTO mandy_searches (kind, chain, identifier, first_seen_ms, last_seen_ms, last_outcome)
    VALUES (NEW.kind, NEW.chain, NEW.identifier, NEW.observed_at_ms, NEW.observed_at_ms, NEW.outcome)
    ON CONFLICT (kind, chain, identifier) DO UPDATE SET
        first_seen_ms = MIN(mandy_searches.first_seen_ms, excluded.first_seen_ms),
        last_seen_ms = MAX(mandy_searches.last_seen_ms, excluded.last_seen_ms),
        search_count = mandy_searches.search_count + 1,
        last_outcome = CASE WHEN excluded.last_seen_ms >= mandy_searches.last_seen_ms
            THEN excluded.last_outcome ELSE mandy_searches.last_outcome END;
END;

CREATE TABLE IF NOT EXISTS mandy_daily_budget (
    day TEXT NOT NULL,
    operation TEXT NOT NULL,
    used INTEGER NOT NULL,
    PRIMARY KEY (day, operation)
) WITHOUT ROWID;

CREATE VIEW IF NOT EXISTS mandy_pending_review AS
SELECT kind, chain, identifier, search_count, first_seen_ms, last_seen_ms, last_outcome
FROM mandy_searches
WHERE review_status = 'PENDING';
