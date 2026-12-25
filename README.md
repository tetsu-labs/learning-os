# Learning OS

個人の継続学習ログから弱点と復習優先度を推定する、資格横断Learning OS。

## MVP

- Chrome Extension (Manifest V3)
- Content Script
- Popup UI
- Ping-t Adapter / resilient Parser
- JSON保存
- Keyword / Knowledge / Analytics Engines
- Context Glossary
- Error Log Export

## Backend

- FastAPI
- SQLite
- Weakness Engine
- Pattern Classifier
- Review Scheduler

## Learning Pipeline

```text
Ping-t
  -> Chrome Extension
  -> normalized Question / AnswerLog
  -> Learning OS API
  -> Weakness Analysis
  -> Review Priority
  -> Anki
```

## Repository structure

```text
extension/   Chrome Extension
backend/     FastAPI + SQLite + learning engines
docs/        architecture / plugin specs
```

## Roadmap

1. Anki export / sync boundary
2. Extension -> Backend learning-event API
3. Adaptive weakness calibration
4. AI error analysis
5. CCNA plugin
6. LPIC plugin
7. Azure plugin

## Principles

- Core learning logic is certification-agnostic.
- Source-specific extraction stays in adapters/plugins.
- Third-party question datasets and explanations are not distributed in this repository.
- Personal learning histories remain user-owned data.
- The architecture must remain portable to a future web application.

## Cross-thread handoff

別スレから開発を継続するときは、[引き継ぎ要点・実データでの完了条件・公開方針案](docs/THREAD_HANDOFF.md)と[統合設計](docs/INTEGRATION.md)を最初に参照してください。実装状況は最新コードと検証記録で確認し、過去の完成度％は進捗指標に使用しません。
