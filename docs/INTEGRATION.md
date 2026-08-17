# Universal Learning OS Lite Integration

Universal Learning OS Lite is the only product shell.

## Modules

- English + FE Reading Learner -> `modules/reader`
- Ping-t Study Navigator -> `modules/exam_navigator`
- Shared review/export -> `modules/review`, `modules/export`

## Single source of truth

All learning targets use `Concept`. All learning activity is appended as immutable `LearningEvent` records. Derived fields such as mastery and weakness can be rebuilt from events.

Example:

```text
Web Reader sees OSPF
  -> Concept: OSPF
  -> encounter / recall event

Ping-t misses OSPF
  -> same Concept: OSPF
  -> wrong_answer event

Anki recalls OSPF
  -> same Concept: OSPF
  -> recall_success event
```

## Migration

Before converting legacy Reader, Ping-t or Lite data, export a backup JSON. Migration is non-destructive and emits new Concept/Event records without mutating the input payload.

## Dictionary boundary

Dictionary content belongs under `dictionaries/<profile>/`. Core engines must not hard-code AWS, CCNA, FE, Linux or English vocabulary.

## UI target

- Today: Daily Review, priority concepts, recent errors
- Learn: Reader, Ping-t, subtitles, manual Concept entry
- Progress: weakness/mastery, category performance, history, exports

## Platform boundary

Chrome Extension and future Android clients must use the same Concept/Event interchange format. Platform-specific databases are implementation details, not separate domain models.
