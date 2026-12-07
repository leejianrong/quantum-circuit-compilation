"""The Circuit lab tab (view model in `dashboard.lab`): optimisation history and the lever map."""

from typing import Any

import indah

from bench import ledger, logbook, plots
from dashboard import data, lab

OUTCOME_TONES = {
    "promoted": "ok",
    "positive": "ok",
    "negative": "warn",
    "inconclusive": "info",
    "correction": "neutral",
    "n/a": "neutral",
}


def history_card(rows: list[ledger.Row], metas: list[dict[str, Any]], promos: list[dict[str, Any]]) -> Any:
    bench = indah.Signal(lab.BENCHES[0])
    series = data.progress_series(rows)
    origin = plots.timeline_origin(rows)
    charts = [
        indah.Show(
            lambda b=b: bench.value == b,
            [
                indah.Chart(
                    indah.chart_rows({b: series[b]}),
                    series=[{"label": f"{b} (ours)", "stroke": plots.COLORS[b], "kind": "step", "width": 3}],
                    title=f"{b}: our best verified ratio over time (dashed rules are promotions)",
                    x_label=f"hours since {origin:%Y-%m-%d %H:%M} UTC",
                    y_label="baseline cost / cost",
                    rules=lab.promotion_rules(promos, b, origin, plots.COLORS["score"]),
                    points=True,
                    height=280,
                )
            ],
        )
        for b in lab.BENCHES
    ]
    chosen: indah.Signal[str | None] = indah.Signal(None)
    evs = indah.computed(lambda: lab.events(metas, promos, bench.value))
    table = indah.Table(
        rows=lambda: evs.value,
        key="id",
        selected=chosen,
        search=True,
        page_size=10,
        columns=[
            indah.Col("date", title="Date", kind="time", width="11ch"),
            indah.Col("kind", title="Kind", width="11ch"),
            indah.Col("outcome", title="Outcome", kind="badge", tones=OUTCOME_TONES, width="12ch"),
            indah.Col("title", title="What", truncate=True, max_width="90ch"),
        ],
    )
    return indah.Card(
        [
            indah.Text(
                "Pick a benchmark: the chart is what it did to our verified score, the table is everything "
                "we tried on it, newest first, rejected ideas included.",
                variant="caption",
            ),
            indah.Select(bench, options=[(b, b) for b in lab.BENCHES], label="Benchmark"),
            *charts,
            table,
            indah.Text(lambda: lab.event_detail(evs.value, chosen.value), markdown=True),
        ],
        title="What we tried",
    )


def lever_card(metas: list[dict[str, Any]]) -> Any:
    chosen: indah.Signal[str | None] = indah.Signal(None)
    return indah.Card(
        [
            indah.Text(
                "Every method tag in the log against the three benchmarks, with how its entries came out: "
                "+ positive, - negative, ? inconclusive, c correction. Empty cells are untried.",
                variant="caption",
            ),
            indah.Table(
                rows=lab.lever_rows(metas),
                key="method",
                selected=chosen,
                search=True,
                page_size=12,
                columns=[
                    indah.Col("method", title="Method", kind="mono", width="22ch"),
                    *[indah.Col(b, title=b, width="18ch") for b in lab.BENCHES],
                    indah.Col("total", title="Entries", kind="number", width="9ch"),
                ],
            ),
            indah.Text(lambda: lab.lever_detail(metas, chosen.value), markdown=True),
        ],
        title="Lever map",
    )


def lab_tab(rows: list[ledger.Row]) -> indah.Component:
    metas = [e.meta for e in logbook.load_entries()]
    promos = lab.load_promotions()
    return indah.Column([history_card(rows, metas, promos), lever_card(metas)], gap="1rem")
