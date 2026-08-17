from __future__ import annotations

import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


def backup_json(payload: Any, destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return path


def migrate_legacy(payload: dict[str, Any], source: str) -> dict[str, list[dict[str, Any]]]:
    """Convert legacy Reader/Ping-t/Lite records without mutating input."""
    data = deepcopy(payload)
    concepts: dict[tuple[str, str], dict[str, Any]] = {}
    events: list[dict[str, Any]] = []

    records = data.get("concepts") or data.get("items") or data.get("history") or []
    for record in records:
        name = str(record.get("name") or record.get("term") or record.get("keyword") or "").strip()
        if not name:
            continue
        concept_type = str(record.get("type") or "other")
        key = (name.casefold(), concept_type)
        concept = concepts.setdefault(key, {
            "concept_id": str(record.get("concept_id") or uuid4()),
            "name": name,
            "type": concept_type,
            "category": str(record.get("category") or "uncategorized"),
            "definition": str(record.get("definition") or ""),
            "importance": float(record.get("importance") or 0),
        })
        event_type = record.get("event_type")
        if not event_type:
            if record.get("wrong") or record.get("is_correct") is False:
                event_type = "wrong_answer"
            elif record.get("is_correct") is True:
                event_type = "correct_answer"
            else:
                event_type = "encounter"
        events.append({
            "event_id": str(uuid4()),
            "timestamp": str(record.get("timestamp") or datetime.now(timezone.utc).isoformat()),
            "concept_id": concept["concept_id"],
            "source": source,
            "event_type": event_type,
            "result": record.get("result"),
            "context": {"legacy_id": record.get("id")},
        })

    return {"concepts": list(concepts.values()), "events": events}
