from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from math import exp
from collections.abc import Iterable

from core.models.concept import Concept
from core.models.learning_event import LearningEvent

class WeaknessEngine:
    """Rebuild Concept state from immutable LearningEvents."""

    def recalculate(self, concept: Concept, events: Iterable[LearningEvent], now: datetime | None = None) -> Concept:
        now = now or datetime.now(timezone.utc)
        ordered = sorted(events, key=lambda event: event.timestamp)
        encounter = wrong = success = failure = correct = 0
        last_seen = None

        for event in ordered:
            last_seen = event.timestamp
            if event.event_type == "encounter": encounter += 1
            elif event.event_type == "wrong_answer": wrong += 1
            elif event.event_type == "correct_answer": correct += 1
            elif event.event_type == "recall_success": success += 1
            elif event.event_type == "recall_failure": failure += 1

        attempts = wrong + correct + success + failure
        positive = correct + success
        accuracy = positive / attempts if attempts else 0.5
        failure_rate = (wrong + failure) / attempts if attempts else 0.0
        age_days = max(0.0, (now - last_seen).total_seconds() / 86400) if last_seen else 30.0
        forgetting = 1.0 - exp(-age_days / 14.0)
        importance = max(0.0, min(1.0, concept.importance / 100.0 if concept.importance > 1 else concept.importance))
        evidence = min(1.0, attempts / 8.0)

        mastery = 100 * max(0.0, min(1.0, accuracy * (0.65 + 0.35 * evidence) * (1.0 - 0.35 * forgetting)))
        weakness = 100 * max(0.0, min(1.0, failure_rate * 0.55 + forgetting * 0.25 + importance * 0.20))

        return replace(
            concept,
            encounter_count=encounter,
            wrong_count=wrong,
            recall_success=success,
            recall_failure=failure,
            mastery_score=round(mastery, 2),
            weakness_score=round(weakness, 2),
            last_seen=last_seen,
        )

    def review_priority(self, concept: Concept, now: datetime | None = None) -> float:
        now = now or datetime.now(timezone.utc)
        overdue = 0.0
        if concept.next_review:
            overdue = max(0.0, min(1.0, (now - concept.next_review).total_seconds() / (7 * 86400)))
        importance = concept.importance / 100.0 if concept.importance > 1 else concept.importance
        score = concept.weakness_score / 100 * 0.60 + max(0.0, min(1.0, importance)) * 0.25 + overdue * 0.15
        return round(100 * min(1.0, score), 2)
