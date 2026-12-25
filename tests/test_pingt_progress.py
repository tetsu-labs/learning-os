import tempfile
import unittest
import csv
import io
from pathlib import Path
from core.storage.store import LearningStore
from core.models.concept import Concept
from core.models.learning_event import LearningEvent
from modules.exam_navigator.progress import ccna_report, report_csv

class TestPingTProgress(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = LearningStore(Path(self.tmp.name) / "personal.sqlite")
        self.store.initialize()
        self.store.register(Concept("c1", "OSPF", "ccna", "routing", definition="not exported"))
        self.store.register(Concept("c2", "=test", "ccna", "switching"))
        self.store.register(Concept("a1", "EC2", "aws", "compute"))

    def log(self, id, concept="c1", event="wrong_answer", source="pingt", context=None):
        entry = LearningEvent(concept_id=concept, source=source, event_type=event,
                              event_id=id, context=context or {})
        self.store.record(entry)
        return entry

    def test_empty(self):
        r = ccna_report(self.store)
        self.assertEqual(r["attempts"], 0)
        self.assertIsNone(r["accuracy_pct"])
        self.assertEqual(r["categories"], [])
        self.assertEqual(len(report_csv(r).splitlines()), 1)

    def test_filtered_deduplicated_and_persistent(self):
        e = self.log("e1", context={"category":"IP connectivity","question_id":"never-export"})
        self.store.record(e)
        self.log("e2", event="correct_answer")
        self.log("e3", concept="a1")
        self.log("e4", source="web_reader")
        self.log("e5", event="encounter")
        r = ccna_report(LearningStore(self.store.path))
        self.assertEqual((r["attempts"], r["incorrect"], r["accuracy_pct"]), (2, 1, 50))
        self.assertEqual(r["categories"][0]["label"], "IP connectivity")
        self.assertTrue(r["categories"][0]["low_sample"])
        self.assertNotIn("never-export", str(r))
        self.assertNotIn("not exported", str(r))
        self.assertEqual(r["topics"][0]["attempts"], 2)

    def test_csv_and_formula_protection(self):
        self.log("e1", concept="c2", context={"category":"日本語, VLAN"})
        report = ccna_report(self.store)
        data = report_csv(report)
        self.assertTrue(data.startswith("\ufeff"))
        row, = list(csv.DictReader(io.StringIO(data.lstrip("\ufeff"))))
        self.assertEqual(row["topic"], "'=test")
        self.assertEqual(row["category"], "日本語, VLAN")
        self.assertEqual(row["correct"], "false")

if __name__ == "__main__":
    unittest.main()
