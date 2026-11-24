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
