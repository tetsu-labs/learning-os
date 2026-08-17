from __future__ import annotations

from core.models.learning_event import LearningEvent

class ExamNavigatorModule:
    SOURCE = "pingt"

    def answer_event(self, concept_id: str, correct: bool, question_id: str, category: str | None = None) -> LearningEvent:
        return LearningEvent(
            concept_id=concept_id,
            source=self.SOURCE,
            event_type="correct_answer" if correct else "wrong_answer",
            result=correct,
            context={"question_id": question_id, "category": category},
        )

    def unknown_keyword(self, concept_id: str, question_id: str) -> LearningEvent:
        return LearningEvent(
            concept_id=concept_id,
            source=self.SOURCE,
            event_type="definition_opened",
            context={"question_id": question_id, "reason": "unknown_keyword"},
        )
