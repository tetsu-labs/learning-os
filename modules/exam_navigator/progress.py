"""Read-only reports over existing user-recorded CCNA answer events."""
import csv
import io
from collections import defaultdict
from contextlib import closing
import json

FIELDS = ("event_id", "timestamp", "concept_id", "topic", "category", "correct")

def ccna_report(store):
    with closing(store.connect()) as connection:
        rows = connection.execute("""
            SELECT e.event_id, e.timestamp, e.concept_id, c.name AS topic,
                   c.category, e.context_json, e.event_type
            FROM learning_events e JOIN concepts c USING (concept_id)
            WHERE c.type = 'ccna' AND e.source = 'pingt'
              AND e.event_type IN ('correct_answer', 'wrong_answer')
            ORDER BY e.timestamp, e.event_id
        """).fetchall()
    records = []
    for row in rows:
        # Use the category captured at answer time, not a later concept edit.
        context = json.loads(row["context_json"])
        category = context.get("category") if isinstance(context, dict) else None
        record = {key: row[key] for key in FIELDS if key != "correct"}
        record["category"] = category if isinstance(category, str) and category.strip() else row["category"]
        record["correct"] = row["event_type"] == "correct_answer"
        records.append(record)

    def summarize(keys):
        groups = defaultdict(lambda: [0, 0])
        for r in records:
            group = groups[keys(r)]
            group[0] += 1
            group[1] += int(r["correct"])
        result = []
        for label, (n, correct) in groups.items():
            result.append({"label": label, "attempts": n, "correct": correct,
                           "incorrect": n - correct,
                           "accuracy_pct": round(100 * correct / n, 2),
                           "low_sample": n < 5})
        # Rank by observed error count; don't imply small samples are conclusive.
        return sorted(result, key=lambda r: (-r["incorrect"], r["accuracy_pct"], r["label"]))

    total = len(records)
    correct = sum(r["correct"] for r in records)
    return {"schema_version": 1, "source": "pingt", "certification": "ccna",
            "scope": "user-recorded answer events only",
            "attempts": total, "correct": correct, "incorrect": total - correct,
            "accuracy_pct": round(100 * correct / total, 2) if total else None,
            "categories": summarize(lambda r: r["category"]),
            "topics": summarize(lambda r: r["topic"]),
            "records": records}

def report_csv(report):
    def safe(value):
        if isinstance(value, bool):
            return "true" if value else "false"
        # Spreadsheet formula injection protection for manually entered strings.
        if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + value
        return value
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(FIELDS)
    for record in report["records"]:
        writer.writerow([safe(record[field]) for field in FIELDS])
    return "\ufeff" + output.getvalue()
