from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

EventSource = Literal["web_reader", "pingt", "anki", "daily_review", "subtitle", "manual"]
EventType = Literal["encounter", "definition_opened", "wrong_answer", "correct_answer", "recall_success", "recall_failure", "mastered"]

@dataclass(slots=True)
class LearningEvent:
    concept_id: str
    source: EventSource
    event_type: EventType
    result: str | bool | float | None = None
    context: dict[str, Any] = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
