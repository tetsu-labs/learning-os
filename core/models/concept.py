from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

ConceptType = Literal["word", "phrase", "phrasal_verb", "grammar", "fe", "ccna", "aws", "linux", "java", "other"]

@dataclass(slots=True)
class Concept:
    concept_id: str
    name: str
    type: ConceptType
    category: str
    definition: str = ""
    importance: float = 0.0
    encounter_count: int = 0
    wrong_count: int = 0
    recall_success: int = 0
    recall_failure: int = 0
    mastery_score: float = 0.0
    weakness_score: float = 0.0
    last_seen: datetime | None = None
    next_review: datetime | None = None
    aliases: list[str] = field(default_factory=list)
    profiles: list[str] = field(default_factory=list)
