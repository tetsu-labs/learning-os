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
