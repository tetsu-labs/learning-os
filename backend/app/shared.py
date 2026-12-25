from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from core.models.concept import Concept
from core.models.learning_event import LearningEvent
from core.storage.store import LearningStore
from core.scheduler.review import ReviewScheduler
from modules.export.service import ExportService
from .db import DB_PATH

router = APIRouter(prefix="/api/v2")
store = LearningStore(DB_PATH)

@router.post("/concepts")
def register(concept: Concept):
    import sqlite3
    try:
        store.register(concept)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, "Concept name/type already registered") from exc
    return {"ok": True}

@router.get("/concepts")
def concepts():
    return store.concepts()

@router.post("/events")
def record(event: LearningEvent):
    try:
        return store.record(event)
    except KeyError as exc:
        raise HTTPException(404, "Unknown concept") from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

@router.get("/reviews")
def reviews(limit: int = Query(20, ge=10, le=30)):
    return ReviewScheduler().daily_review(store.concepts(), limit)

@router.get("/anki", response_class=PlainTextResponse)
def anki():
    export = ExportService()
    return export.anki_tsv(export.select_for_anki(store.concepts()))

import csv
from pydantic import BaseModel, Field
from typing import Literal
from core.storage.transfer import import_cards

class ImportRequest(BaseModel):
    text: str = Field(max_length=5_000_000)
    kind: str = "word"
    delimiter: Literal[",", "\t"] = ","

@router.post("/import")
def import_csv(payload: ImportRequest):
    try:
        return import_cards(store, payload.text, payload.kind, payload.delimiter)
    except (ValueError, csv.Error) as exc:
        raise HTTPException(422, str(exc)) from exc

from tempfile import TemporaryDirectory
from pathlib import Path
from uuid import uuid4
import sqlite3
from fastapi import Request
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from core.storage.transfer import snapshot

@router.get("/backup")
def download_backup():
    temp = TemporaryDirectory(prefix="learning-os-")
    target = Path(temp.name) / "learning-os.sqlite3"
    try:
        snapshot(store.path, target)
    except (OSError, ValueError, sqlite3.DatabaseError) as exc:
        temp.cleanup()
        raise HTTPException(500, "Backup verification failed") from exc
    return FileResponse(target, media_type="application/vnd.sqlite3",
                        filename="learning-os-backup.sqlite3",
                        headers={"Cache-Control": "no-store"},
                        background=BackgroundTask(temp.cleanup))

MAX_RESTORE_BYTES = 100 * 1024 * 1024

@router.post("/restore/stage")
async def stage_restore(request: Request):
    # Only explicit local UI requests are accepted. Never replace the active DB.
    if request.headers.get("content-type") != "application/vnd.sqlite3":
        raise HTTPException(415, "Expected SQLite file")
    if request.headers.get("origin") not in ("http://127.0.0.1:8000", "http://localhost:8000"):
        raise HTTPException(403, "Use the local dashboard")
    from starlette.concurrency import run_in_threadpool
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(prefix="learning-os-recovery-") as temp:
        incoming = Path(temp) / "incoming.sqlite3"
        size = 0
        with incoming.open("xb") as f:
            async for chunk in request.stream():
                size += len(chunk)
                if size > MAX_RESTORE_BYTES:
                    raise HTTPException(413, "Maximum 100 MiB")
                f.write(chunk)
        with incoming.open("rb") as f:
            if f.read(16) != b"SQLite format 3\x00":
                raise HTTPException(422, "Invalid SQLite header")
        # Use a fresh filename alongside the configured database.
        target = Path(store.path).resolve().parent / ("restored-" + uuid4().hex + ".sqlite3")
        try:
            await run_in_threadpool(snapshot, incoming, target)
        except (OSError, ValueError, sqlite3.DatabaseError) as exc:
            raise HTTPException(422, "Backup could not be verified") from exc
    return {"filename": target.name, "active_database_changed": False}

# Personal answer-history reports, not a scraper or a question bank export.
from modules.exam_navigator.progress import ccna_report, report_csv
from fastapi.responses import JSONResponse, Response

@router.get("/pingt/ccna")
def pingt_ccna_progress():
    return JSONResponse(ccna_report(store), headers={"Cache-Control": "no-store"})

@router.get("/pingt/ccna/csv")
def pingt_ccna_csv():
    return Response(report_csv(ccna_report(store)), media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="pingt-ccna.csv"',
                             "Cache-Control": "no-store"})
