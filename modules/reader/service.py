from __future__ import annotations

from core.models.learning_event import LearningEvent

class ReaderModule:
    SOURCE = "web_reader"

    def encounter(self, concept_id: str, context: dict | None = None) -> LearningEvent:
        return LearningEvent(concept_id=concept_id, source=self.SOURCE, event_type="encounter", context=context or {})

    def definition_opened(self, concept_id: str, context: dict | None = None) -> LearningEvent:
        return LearningEvent(concept_id=concept_id, source=self.SOURCE, event_type="definition_opened", context=context or {})

    def recall(self, concept_id: str, success: bool, context: dict | None = None) -> LearningEvent:
        return LearningEvent(concept_id=concept_id, source=self.SOURCE, event_type="recall_success" if success else "recall_failure", result=success, context=context or {})

    def mastered(self, concept_id: str, context: dict | None = None) -> LearningEvent:
        return LearningEvent(concept_id=concept_id, source=self.SOURCE, event_type="mastered", result=True, context=context or {})
