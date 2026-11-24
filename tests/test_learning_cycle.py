from core.models.concept import Concept
from core.storage.store import LearningStore
from core.scheduler.review import ReviewScheduler
from modules.reader.service import ReaderModule
from modules.exam_navigator.service import ExamNavigatorModule
from modules.export.service import ExportService

def test_persistent_cycle(tmp_path):
    path = tmp_path / "learning.db"
    store = LearningStore(path)
    store.initialize()
    store.register(Concept("ospf", "OSPF", "ccna", "routing", definition="Link-state protocol", importance=.9))
    reader = ReaderModule()
    exam = ExamNavigatorModule()
    store.record(reader.encounter("ospf"))
    event = exam.answer_event("ospf", False, "q1")
    store.record(event)
    store.record(event)
    store.record(reader.recall("ospf", False))
    reopened = LearningStore(path)
    concept, = reopened.concepts()
    assert concept.encounter_count == 1
    assert concept.wrong_count == 1
    assert concept.recall_failure == 1
    assert concept.next_review is not None
    assert ReviewScheduler().daily_review([concept])[0].concept_id == "ospf"
    export = ExportService()
    assert "OSPF" in export.anki_tsv(export.select_for_anki([concept]))
    reopened.record(reader.recall("ospf", True))
    assert reopened.concepts()[0].recall_success == 1
