# Data import and recovery

Import UTF-8 CSV with name,definition or Front,Back headers, or choose TSV for tab-separated files. Optional columns: type, category, importance (0–1). Existing normalized name/type pairs are skipped. Invalid rows abort the whole import. Limits: 5 MB and 20,000 rows. Anki scheduling, tags and media are not imported.

## Backup
From the repository root, with an initialized database:
```
python -m core.storage.transfer learning_os.sqlite3 backup.sqlite3
```
SQLite online backup includes committed WAL data. Keep the backup outside the repository and do not commit it.

## Restore (non-destructive)
Stop the application. Create a new file from a trusted backup:
```
python -m core.storage.transfer backup.sqlite3 restored.sqlite3
```
In PowerShell:
```
$env:LEARNING_OS_DB = (Resolve-Path restored.sqlite3).Path
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
Verify the dashboard, counts, and review history. The original database remains untouched. Never restore untrusted SQLite files. Integrity and foreign-key checks do not authenticate the source or guarantee semantic correctness. Existing destination files are rejected.
