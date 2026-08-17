from datetime import datetime, timedelta, timezone

from core.models.concept import Concept
from core.models.learning_event import LearningEvent
from core.weakness.engine import WeaknessEngine
from core.scheduler.review import ReviewScheduler
from modules.reader.service import ReaderModule
from modules.exam_navigator.service import ExamNavigatorModule
from modules.export.service import ExportService


def test_reader_and_exam_share_same_concept():
    concept = Concept("ospf", "OSPF", "ccna", "routing", importance=0.9)
    reader = ReaderModule()
    exam = ExamNavigatorModule()
    events = [reader.encounter("ospf"), reader.recall("ospf", False), exam.answer_event("ospf", False, "q1")]
    updated = WeaknessEngine().recalculate(concept, events)
    assert updated.encounter_count == 1
    assert updated.recall_failure == 1
    assert updated.wrong_count == 1
    assert updated.weakness_score > 50


def test_daily_review_is_limited_to_10_30():
    now = datetime.now(timezone.utc)
    concepts = [Concept(str(i), f"C{i}", "other", "x", weakness_score=90, next_review=now - timedelta(days=1)) for i in range(40)]
    result = ReviewScheduler().daily_review(concepts, limit=20, now=now)
    assert len(result) == 20


def test_anki_selection_filters_low_value_concepts():
    strong = Concept("a", "A", "aws", "x", definition="A", importance=.9, weakness_score=80)
    weak = Concept("b", "B", "aws", "x", definition="B", importance=.2, weakness_score=90)
    selected = ExportService().select_for_anki([strong, weak])
    assert [c.concept_id for c in selected] == ["a"]
