# CCNA Anki vocabulary — canonical source

This directory is the single source of truth for CCNA vocabulary cards.

- **Canonical CSV:** `ccna_anki_keywords.csv` (293 records as of 2026-11-23)
- Encoding: UTF-8; header: `Front,Back,学習優先度,出題パターン,確認方法,分野,Tags`
- When a card changes, update this file rather than creating another deck in a separate conversation.
- Review changes in Git history and check duplicate Front terms, empty fields, and topic-to-question consistency.
- Frequency/priority is an editorial estimate, **not** Cisco-published item frequency.
- Content has received rule-based corrections but has **not** undergone a complete manual 293-item technical audit.

## Anki import

1. Import CSV into an Anki note type with seven fields (or map columns to existing fields).
2. Map `Front` and `Back` to the displayed card fields and `Tags` to Anki tags.
3. Set the first field as the unique key and use Anki's **update existing notes** option for subsequent imports.
4. Back up your Anki collection before the first import or a large update.

**Important:** GitHub updates do not automatically update Anki. AnkiConnect or a local Anki add-on/script could enable synchronization while Anki Desktop is running; this is not configured here. Avoid one-way overwrite of review history. Do not assume AnkiWeb has an official public deck-edit API.

## Future additions

Keep one canonical entry per concept; check synonyms, version-specific exam scope, and duplicates before merging. Use pull requests when possible. Do not treat card counts as a measure of CCNA exam coverage.
