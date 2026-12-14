ALTER TABLE tasks ADD COLUMN owner_id VARCHAR(64) NOT NULL DEFAULT 'legacy', ADD COLUMN title_key VARCHAR(64);
UPDATE tasks SET title_key = LOWER(SHA2(CONVERT(title USING utf8mb4),256));
ALTER TABLE tasks MODIFY title_key VARCHAR(64) NOT NULL;
ALTER TABLE tasks ADD CONSTRAINT uq_tasks_owner_title UNIQUE(owner_id,title_key);
