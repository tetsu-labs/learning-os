ALTER TABLE tasks ADD COLUMN owner_id VARCHAR(64) DEFAULT 'legacy' NOT NULL;
ALTER TABLE tasks ADD COLUMN title_key VARCHAR(64);
UPDATE tasks SET title_key = LOWER(RAWTOHEX(HASH('SHA-256', STRINGTOUTF8(title))));
ALTER TABLE tasks ALTER COLUMN title_key SET NOT NULL;
ALTER TABLE tasks ADD CONSTRAINT uq_tasks_owner_title UNIQUE(owner_id,title_key);
