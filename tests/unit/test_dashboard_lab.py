"""View models of the Circuit lab tab (no indah needed)."""

from datetime import UTC, datetime
from typing import Any

from dashboard import lab

METAS: list[dict[str, Any]] = [
    {"id": "a", "date": "2026-11-01", "title": "A", "type": "experiment", "benchmark": "dqi",
     "outcome": "positive", "methods": ["fit", "port"]},
    {"id": "b", "date": "2026-11-05", "title": "B", "type": "experiment", "benchmark": "dqi",
     "outcome": "negative", "methods": ["fit"]},
    {"id": "c", "date": "2026-11-03", "title": "C", "type": "run", "benchmark": "invsqrt",
     "outcome": "inconclusive", "methods": ["fit"]},
    {"id": "d", "date": "2026-11-04", "title": "D", "type": "decision", "benchmark": "infra",
     "outcome": "n/a", "methods": ["fit", "tooling"]},
]  # fmt: skip
PROMOS = [
    {"bench": "dqi", "cost": 90.0, "prev_cost": 100.0, "ts": "2026-11-06T12:00:00+00:00", "sha256": "ab" * 32}
]


def test_lever_rows_count_outcomes_per_benchmark_and_skip_infra() -> None:
    rows = {r["method"]: r for r in lab.lever_rows(METAS)}
    assert rows["fit"]["dqi"] == "1+ 1-" and rows["fit"]["invsqrt"] == "1?" and rows["fit"]["total"] == 3
    assert rows["fit"]["dfthcsos"] == ""
    assert "tooling" not in rows  # only tagged on an infra entry
    assert lab.lever_rows(METAS)[0]["method"] == "fit"  # most used first


def test_events_merge_entries_and_promotions_newest_first() -> None:
    evs = lab.events(METAS, PROMOS, "dqi")
    assert [e["id"] for e in evs] == ["promo-abababab", "b", "a"]
    assert "-10.00% cost" in str(evs[0]["title"])
    assert lab.events(METAS, PROMOS, "invsqrt")[0]["id"] == "c"


def test_details_link_the_entries() -> None:
    assert "entries/b.md" in lab.lever_detail(METAS, "fit") and "2026-11-05" in lab.lever_detail(METAS, "fit")
    evs = lab.events(METAS, PROMOS, "dqi")
    assert "Open the log entry" in lab.event_detail(evs, "a")
    assert "Open the log entry" not in lab.event_detail(evs, "promo-abababab")
    assert lab.event_detail(evs, None).startswith("Select")


def test_promotion_rules_sit_at_hours_since_origin() -> None:
    origin = datetime(2026, 11, 6, 0, 0, tzinfo=UTC)
    assert lab.promotion_rules(PROMOS, "dqi", origin, "#000")[0]["x"] == 12.0
    assert lab.promotion_rules(PROMOS, "invsqrt", origin, "#000") == []
