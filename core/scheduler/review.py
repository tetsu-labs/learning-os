from __future__ import annotations

from datetime import datetime, timedelta, timezone
from collections.abc import Iterable

from core.models.concept import Concept
from core.weakness.engine import WeaknessEngine

class ReviewScheduler:
    def __init__(self, weakness_engine: WeaknessEngine | None = None):
        self.weakness_engine = weakness_engine or WeaknessEngine()

    def schedule_next(self, concept: Concept, success: bool, now: datetime | None = None) -> datetime:
        now = now or datetime.now(timezone.utc)
        mastery = max(0.0, min(100.0, concept.mastery_score))
        if not success:
            days = 1
        elif mastery < 40:
            days = 2
        elif mastery < 70:
            days = 5
        elif mastery < 90:
            days = 14
        else:
            days = 30
        return now + timedelta(days=days)

    def daily_review(self, concepts: Iterable[Concept], limit: int = 20, now: datetime | None = None) -> list[Concept]:
        now = now or datetime.now(timezone.utc)
        eligible = [c for c in concepts if c.next_review is None or c.next_review <= now or c.weakness_score >= 60]
        eligible.sort(key=lambda c: self.weakness_engine.review_priority(c, now), reverse=True)
        return eligible[: max(10, min(30, limit))]
