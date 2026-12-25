# Ping-t CCNA records — audit and verification

2026-12-25. Existing product: Learning OS, not a new extension.

| Source | Observed code | Decision |
|---|---|---|
| v13 Similarity Cluster archive | DOM question/answer/explanation capture, cumulative and weakness-ranking CSV, similarity clustering | Do not reintroduce site-content capture |
| full tool archive | DOM parsing/observer and local score/session modules | Do not reintroduce observer |
| v23 inference patch | AWS inference/CSV integration examples | Not a CCNA progress collector |
| latest app archive | AWS concept build: inference, priority, risk and review queue modules | Not a deployable CCNA collector |
| Musk minimal / auto archives | Manual AWS result vector / automatic DOM detection respectively | Preserve only independent manual-entry approach |
| current GitHub extension | Reader context menu, manual Ping-t answer entry, pending retry with stable event ID | Reuse |
| current shared backend | Concept + immutable LearningEvent, weakness engine, review schedule, Anki exporter, DB backup | Reuse existing storage and review logic |
| missing | Personal CCNA answer-history JSON/CSV endpoints and category/topic counts exposed to extension | Implemented here |

Ping-t individual terms (https://mondai.ping-t.com/g/contents/terms)
prohibit scraping and reproducing site content. No site host permission,
DOM extraction, new network access to Ping-t, or question-bank export is
added. The Reader also ignores Ping-t context-menu selections. User data
remains local; do not commit personal exports to GitHub.

The report is observational, not a calibrated pass-probability estimator.
Existing data from a different browser extension or the site is not
automatically migrated; legacy logs can mix question content and personal
records and must not be blindly imported.

## Verification

Run `python -m unittest discover -s tests -p test_pingt_progress.py -v`
and `node --test extension/replay.test.cjs`.
Local checks: 3 report tests and 5 replay/Reader tests passed; Python compilation and
JS syntax checks passed. The full pytest suite could not be executed locally
because pytest/FastAPI were not installed. CI is configured to run pytest.
Live Chrome and actual user records are not tested.
