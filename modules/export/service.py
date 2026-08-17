from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict
from collections.abc import Iterable

from core.models.concept import Concept

class ExportService:
    def select_for_anki(self, concepts: Iterable[Concept], min_importance: float = 0.6, min_weakness: float = 60, min_failures: int = 2) -> list[Concept]:
        def importance(c: Concept) -> float:
            return c.importance / 100 if c.importance > 1 else c.importance
        return [c for c in concepts if importance(c) >= min_importance and (c.weakness_score >= min_weakness or c.recall_failure + c.wrong_count >= min_failures)]

    def json(self, concepts: Iterable[Concept]) -> str:
        return json.dumps([asdict(c) for c in concepts], ensure_ascii=False, indent=2, default=str)

    def csv(self, concepts: Iterable[Concept]) -> str:
        rows = list(concepts)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["concept_id", "name", "type", "category", "definition", "importance", "mastery_score", "weakness_score", "next_review"])
        for c in rows:
            writer.writerow([c.concept_id, c.name, c.type, c.category, c.definition, c.importance, c.mastery_score, c.weakness_score, c.next_review or ""])
        return output.getvalue()

    def anki_tsv(self, concepts: Iterable[Concept]) -> str:
        lines = ["Front\tBack\tTags"]
        for c in concepts:
            tags = " ".join([c.type, c.category, *c.profiles]).replace("\t", " ")
            lines.append(f"{self._clean(c.name)}\t{self._clean(c.definition)}\t{self._clean(tags)}")
        return "\n".join(lines)

    @staticmethod
    def _clean(value: str) -> str:
        return value.replace("\t", " ").replace("\r", " ").replace("\n", "<br>")
