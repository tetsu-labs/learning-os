import csv
import io
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

TYPES = {"word","phrase","phrasal_verb","grammar","fe","ccna","aws","linux","java","other"}
MAX_BYTES = 5_000_000

def import_cards(store, text, kind="word", delimiter=","):
    if kind not in TYPES or delimiter not in (",", "\t"):
        raise ValueError("Invalid type or delimiter")
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise ValueError("File too large")
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")), delimiter=delimiter, strict=True)
    fields = reader.fieldnames or []
    if len(fields) != len(set(fields)):
        raise ValueError("Duplicate headers")
    if {"Front", "Back"} <= set(fields):
        name_key, definition_key = "Front", "Back"
    elif {"name", "definition"} <= set(fields):
        name_key, definition_key = "name", "definition"
    else:
        raise ValueError("Expected name,definition or Front,Back headers")
    rows = []
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f"Malformed row {reader.line_num}")
        name = row[name_key].strip()
        definition = row[definition_key].strip()
        typ = row.get("type", "").strip() or kind
        category = row.get("category", "").strip() or "imported"
        importance = float(row.get("importance", "").strip() or ".9")
        if not name or not definition or typ not in TYPES or not math.isfinite(importance) or not 0 <= importance <= 1:
            raise ValueError(f"Invalid row {reader.line_num}")
        rows.append((str(uuid4()),name,name.casefold(),typ,category,definition,importance))
        if len(rows)>20000:
            raise ValueError("Maximum 20000 rows")
    inserted = 0
    with closing(store.connect()) as c, c:
        c.execute("BEGIN IMMEDIATE")
        for values in rows:
            inserted += c.execute("""INSERT INTO concepts
                (concept_id,name,normalized_name,type,category,definition,importance)
                VALUES (?,?,?,?,?,?,?) ON CONFLICT(normalized_name,type) DO NOTHING""", values).rowcount
    return {"inserted":inserted,"skipped":len(rows)-inserted}

def verify_snapshot(connection):
    if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("SQLite integrity check failed")
    if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
        raise ValueError("Foreign key check failed")
    required = {"concepts","learning_events","questions","answer_logs"}
    tables = {r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if not required <= tables:
        raise ValueError("Not a complete Learning OS database")

def snapshot(source, destination):
    """Create a new consistent SQLite snapshot; never overwrite a file."""
    source, destination = Path(source), Path(destination)
    if not source.is_file():
        raise ValueError("Source database missing")
    if source.resolve() == destination.resolve():
        raise ValueError("Source equals destination")
    # Exclusive creation protects existing backups, even with concurrent callers.
    with destination.open("xb"):
        pass
    try:
        with closing(sqlite3.connect(source.resolve().as_uri()+"?mode=ro", uri=True)) as src, closing(sqlite3.connect(destination)) as dst:
            verify_snapshot(src)
            src.backup(dst)
            verify_snapshot(dst)
    except BaseException:
        destination.unlink(missing_ok=True)
        raise

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Backup or restore to a NEW database file. Stop the server before switching databases.")
    parser.add_argument("source")
    parser.add_argument("destination")
    args = parser.parse_args()
    snapshot(args.source, args.destination)
    print("Verified database copied:", args.destination)
