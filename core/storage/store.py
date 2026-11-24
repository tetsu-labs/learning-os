from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone
import json
import sqlite3
from pathlib import Path

from core.models.concept import Concept
from core.models.learning_event import LearningEvent
from core.weakness.engine import WeaknessEngine
from core.scheduler.review import ReviewScheduler


class LearningStore:
    def __init__(self, path):
        self.path = path

    def connect(self):
        c = sqlite3.connect(self.path, timeout=15)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        return c

    def initialize(self):
        with closing(self.connect()) as c, c:
            c.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))

    def register(self, concept):
        with closing(self.connect()) as c, c:
            c.execute("""INSERT INTO concepts
                (concept_id,name,normalized_name,type,category,definition,importance,aliases_json,profiles_json)
                VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(concept_id) DO NOTHING""",
                (concept.concept_id,concept.name,concept.name.strip().casefold(),concept.type,
                 concept.category,concept.definition,concept.importance,json.dumps(concept.aliases),json.dumps(concept.profiles)))

    @staticmethod
    def decode(row):
        d = dict(row)
        d.pop("normalized_name")
        for key in ("aliases", "profiles"):
            d[key] = json.loads(d.pop(key+"_json"))
        for key in ("last_seen", "next_review"):
            d[key] = datetime.fromisoformat(d[key]) if d[key] else None
        return Concept(**d)

    def concepts(self):
        with closing(self.connect()) as c:
            return [self.decode(r) for r in c.execute("SELECT * FROM concepts ORDER BY concept_id")]

    def record(self, event):
        if event.timestamp.utcoffset() is None:
            raise ValueError("timestamp must include timezone")
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT * FROM concepts WHERE concept_id=?", (event.concept_id,)).fetchone()
            if row is None:
                raise KeyError(event.concept_id)
            cur = c.execute("""INSERT INTO learning_events
                (event_id,timestamp,concept_id,source,event_type,result_json,context_json)
                VALUES (?,?,?,?,?,?,?) ON CONFLICT(event_id) DO NOTHING""",
                (event.event_id,event.timestamp.astimezone(timezone.utc).isoformat(),event.concept_id,
                 event.source,event.event_type,json.dumps(event.result),json.dumps(event.context)))
            if not cur.rowcount:
                return self.decode(row)
            events = [LearningEvent(concept_id=r["concept_id"],source=r["source"],event_type=r["event_type"],
                       result=json.loads(r["result_json"]),context=json.loads(r["context_json"]),
                       event_id=r["event_id"],timestamp=datetime.fromisoformat(r["timestamp"]))
                      for r in c.execute("SELECT * FROM learning_events WHERE concept_id=? ORDER BY timestamp,event_id",(event.concept_id,))]
            now = datetime.now(timezone.utc)
            updated = WeaknessEngine().recalculate(self.decode(row),events,now)
            attempts = [e for e in events if e.event_type in ("correct_answer","wrong_answer","recall_success","recall_failure")]
            if attempts:
                last = attempts[-1]
                updated.next_review = ReviewScheduler().schedule_next(updated,last.event_type in ("correct_answer","recall_success"),last.timestamp)
            d = asdict(updated)
            keys = ("encounter_count","wrong_count","recall_success","recall_failure","mastery_score","weakness_score","last_seen","next_review")
            c.execute("UPDATE concepts SET "+",".join(k+"=?" for k in keys)+" WHERE concept_id=?",
                      tuple(d[k].isoformat() if isinstance(d[k],datetime) else d[k] for k in keys)+(event.concept_id,))
            return updated
