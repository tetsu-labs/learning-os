import json, os, sqlite3
from pathlib import Path
DB_PATH = Path(os.getenv("LEARNING_OS_DB", Path(__file__).resolve().parents[2] / "learning_os.sqlite3"))
SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS questions (id TEXT PRIMARY KEY, certification_id TEXT NOT NULL, source TEXT NOT NULL, stem TEXT NOT NULL, payload_json TEXT NOT NULL, updated_at INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS idx_questions_cert ON questions(certification_id);
CREATE TABLE IF NOT EXISTS answer_logs (id TEXT PRIMARY KEY, question_id TEXT NOT NULL, certification_id TEXT NOT NULL, is_correct INTEGER NOT NULL, answered_at INTEGER NOT NULL, elapsed_ms INTEGER, confidence INTEGER, payload_json TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_answer_logs_question ON answer_logs(question_id);
CREATE INDEX IF NOT EXISTS idx_answer_logs_cert_time ON answer_logs(certification_id, answered_at);
"""
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True); c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c
def init_db():
    with connect() as c: c.executescript(SCHEMA)
def upsert_bundle(bundle):
    qc=lc=0
    with connect() as c:
        for q in bundle.questions:
            p=q.model_dump(by_alias=True); c.execute("INSERT INTO questions VALUES(?,?,?,?,?,strftime('%s','now')*1000) ON CONFLICT(id) DO UPDATE SET payload_json=excluded.payload_json, updated_at=excluded.updated_at",(q.id,q.certification_id,q.source,q.stem,json.dumps(p,ensure_ascii=False))); qc+=1
        for l in bundle.answer_logs:
            p=l.model_dump(by_alias=True); c.execute("INSERT INTO answer_logs VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET is_correct=excluded.is_correct, answered_at=excluded.answered_at, elapsed_ms=excluded.elapsed_ms, confidence=excluded.confidence, payload_json=excluded.payload_json",(l.id,l.question_id,l.certification_id,int(l.is_correct),l.answered_at,l.elapsed_ms,l.confidence,json.dumps(p,ensure_ascii=False))); lc+=1
    return {"questions":qc,"answerLogs":lc}
def load_bundle(certification_id):
    from .models import LearningBundle, QuestionIn, AnswerLogIn
    with connect() as c:
        qs=c.execute("SELECT payload_json FROM questions WHERE certification_id=?",(certification_id,)).fetchall(); ls=c.execute("SELECT payload_json FROM answer_logs WHERE certification_id=? ORDER BY answered_at",(certification_id,)).fetchall()
    return LearningBundle(questions=[QuestionIn.model_validate(json.loads(r[0])) for r in qs], answerLogs=[AnswerLogIn.model_validate(json.loads(r[0])) for r in ls])
