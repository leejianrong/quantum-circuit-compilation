"""View models of the Circuit lab tab (QCC-77): what we tried per benchmark and what it did.

Pure functions over the log entries' front matter (`bench.logbook`) and `ledger/promotions.jsonl`, so
they are tested without indah. An "event" is one row of the timeline: a log entry or a promotion.
"""

import json
import pathlib
from collections import defaultdict
from datetime import datetime
from typing import Any

from bench import plots
from dashboard import data

BENCHES = data.BENCHES
OUTCOMES = ("positive", "negative", "inconclusive", "correction", "n/a")
ENTRY_URL = "https://github.com/leejianrong/quantum-circuit-compilation/blob/main/docs/log/entries/"
PROMOTIONS = pathlib.Path("ledger/promotions.jsonl")


def load_promotions(path: pathlib.Path = PROMOTIONS) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text().splitlines() if ln.strip()]


SYMBOLS = {"positive": "+", "negative": "-", "inconclusive": "?", "correction": "c", "n/a": "n/a"}


def mix(outcomes: list[str]) -> str:
    """'2+ 1-' for one grid cell (+ positive, - negative, ? inconclusive, c correction); empty if untried."""
    return " ".join(f"{outcomes.count(o)}{SYMBOLS[o]}" for o in OUTCOMES if o in outcomes)


def lever_rows(metas: list[dict[str, Any]]) -> list[dict[str, object]]:
    """One row per method tag with the outcomes tried on each of the three benchmarks."""
    cells: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for m in metas:
        if m.get("benchmark") not in BENCHES:
            continue
        for method in m.get("methods") or []:
            cells[method][m["benchmark"]].append(str(m.get("outcome")))
    rows = [
        {"method": method, **{b: mix(per.get(b, [])) for b in BENCHES}, "total": sum(map(len, per.values()))}
        for method, per in cells.items()
    ]
    return sorted(rows, key=lambda r: (-int(str(r["total"])), str(r["method"])))


def lever_detail(metas: list[dict[str, Any]], method: str | None) -> str:
    if not method:
        return "Select a method to list the entries that used it."
    hits = [m for m in metas if method in (m.get("methods") or []) and m.get("benchmark") in BENCHES]
    hits.sort(key=lambda m: str(m.get("date")), reverse=True)
    lines = [f"**{method}**: {len(hits)} entries", ""]
    lines += [
        f"- {m['date']} ({m['benchmark']}, {m.get('outcome')}): [{m['title']}]({ENTRY_URL}{m['id']}.md)"
        for m in hits
    ]
    return "\n".join(lines)


def entry_events(metas: list[dict[str, Any]], bench: str) -> list[dict[str, object]]:
    return [
        {
            "id": str(m["id"]),
            "date": str(m["date"]),
            "kind": str(m.get("type")),
            "outcome": str(m.get("outcome")),
            "title": str(m["title"]),
            "methods": ", ".join(m.get("methods") or []),
            "url": f"{ENTRY_URL}{m['id']}.md",
        }
        for m in metas
        if m.get("benchmark") == bench
    ]


def promotion_events(promos: list[dict[str, Any]], bench: str) -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    for p in promos:
        if p.get("bench") != bench:
            continue
        cost, prev = p.get("cost"), p.get("prev_cost")
        change = f", {100 * (cost / prev - 1):+.2f}% cost" if cost and prev else ""
        out.append(
            {
                "id": f"promo-{str(p.get('sha256'))[:8]}",
                "date": str(p.get("ts", ""))[:10],
                "kind": "promotion",
                "outcome": "promoted",
                "title": f"promoted {str(p.get('sha256'))[:8]} at cost {cost:,.0f}{change}",
                "methods": "",
                "url": "",
            }
        )
    return out


def events(metas: list[dict[str, Any]], promos: list[dict[str, Any]], bench: str) -> list[dict[str, object]]:
    """Log entries and promotions of one benchmark, newest first."""
    return sorted(
        entry_events(metas, bench) + promotion_events(promos, bench),
        key=lambda e: str(e["date"]),
        reverse=True,
    )


def event_detail(evs: list[dict[str, object]], event_id: str | None) -> str:
    ev = next((e for e in evs if e["id"] == event_id), None)
    if ev is None:
        return "Select an event to read it."
    head = f"**{ev['title']}**\n\n{ev['date']}, {ev['kind']}, outcome {ev['outcome']}"
    if ev["methods"]:
        head += f", methods: {ev['methods']}"
    return head + (f"\n\n[Open the log entry]({ev['url']})" if ev["url"] else "")


def promotion_rules(
    promos: list[dict[str, Any]], bench: str, origin: datetime, color: str
) -> list[dict[str, Any]]:
    """A vertical rule per promotion of `bench`, at its hours since the chart origin."""
    rules = []
    for p in promos:
        t = plots.parse_ts(p.get("ts"))
        if p.get("bench") == bench and t:
            rules.append({"x": data.hours(t, origin), "label": "promoted", "color": color})
    return rules
