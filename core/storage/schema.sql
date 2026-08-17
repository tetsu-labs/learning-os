PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS concepts (
    concept_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    type TEXT NOT NULL,
    category TEXT NOT NULL,
    definition TEXT NOT NULL DEFAULT '',
    importance REAL NOT NULL DEFAULT 0,
    encounter_count INTEGER NOT NULL DEFAULT 0,
    wrong_count INTEGER NOT NULL DEFAULT 0,
    recall_success INTEGER NOT NULL DEFAULT 0,
    recall_failure INTEGER NOT NULL DEFAULT 0,
    mastery_score REAL NOT NULL DEFAULT 0,
    weakness_score REAL NOT NULL DEFAULT 0,
    last_seen TEXT,
    next_review TEXT,
    aliases_json TEXT NOT NULL DEFAULT '[]',
    profiles_json TEXT NOT NULL DEFAULT '[]',
    UNIQUE(normalized_name, type)
);

CREATE TABLE IF NOT EXISTS learning_events (
    event_id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    concept_id TEXT NOT NULL,
    source TEXT NOT NULL,
    event_type TEXT NOT NULL,
    result_json TEXT,
    context_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY(concept_id) REFERENCES concepts(concept_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_events_concept_time ON learning_events(concept_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_events_source_type ON learning_events(source, event_type);
CREATE INDEX IF NOT EXISTS idx_concepts_review ON concepts(next_review, weakness_score DESC);
