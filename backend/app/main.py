from fastapi import FastAPI, Query
from .db import init_db, upsert_bundle, load_bundle
from .models import LearningBundle
from .engines import WeaknessEngine, PatternClassifier, ReviewScheduler

from .shared import router, store
from .glossary import router as glossary_router

app = FastAPI(title="Learning OS API", version="0.1.0")
app.include_router(router)
app.include_router(glossary_router)
weakness_engine = WeaknessEngine()
pattern_classifier = PatternClassifier()
review_scheduler = ReviewScheduler()

@app.on_event("startup")
def startup() -> None:
    init_db()
    store.initialize()

@app.get("/health")
def health():
    return {"ok": True, "service": "learning-os"}

@app.post("/api/v1/ingest")
def ingest(bundle: LearningBundle):
    return {"ok": True, "saved": upsert_bundle(bundle)}

@app.get("/api/v1/weakness/{certification_id}")
def weakness(certification_id: str, target_type: str = Query("knowledgeNode", pattern="^(domain|keyword|knowledgeNode)$")):
    bundle = load_bundle(certification_id)
    return {"items": weakness_engine.analyze(bundle, target_type)}

@app.get("/api/v1/patterns/{certification_id}")
def patterns(certification_id: str):
    bundle = load_bundle(certification_id)
    return {"items": pattern_classifier.classify(bundle.questions)}

@app.get("/api/v1/reviews/{certification_id}")
def reviews(certification_id: str, limit: int = Query(20, ge=1, le=100)):
    bundle = load_bundle(certification_id)
    return {"items": review_scheduler.schedule(weakness_engine.analyze(bundle, "knowledgeNode"), limit)}

from pathlib import Path
from fastapi.responses import FileResponse

@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(Path(__file__).with_name("dashboard.html"), media_type="text/html")
