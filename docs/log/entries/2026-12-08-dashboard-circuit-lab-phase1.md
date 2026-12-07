---
id: 2026-12-08-dashboard-circuit-lab-phase1
date: 2026-12-08
title: "Dashboard Circuit lab, phase 1: per-benchmark optimisation history and a lever map from the log"
type: decision
benchmark: infra
methods: [dashboard, circuit-viewer]
status: done
outcome: positive
commit: HEAD
prs: []
experiments: []
rows: []
studies: []
backfilled: false
licence_touched: false
---

## Question

The dashboard showed circuits as a table and experiments as a list, but nothing tied what we tried to what it did to a benchmark's score. What is the smallest screen that does, using data we already have?

## Setup

New tab `Circuit lab` (`dashboard/lab.py` view model, `dashboard/lab_view.py` view, `tests/unit/test_dashboard_lab.py`). Inputs: the log entries' front matter, `ledger/promotions.jsonl` and the ledger staircase. Two cards: **What we tried** (benchmark picker, ratio staircase with a dashed rule per promotion, a table of log entries and promotions, newest first, with a link to each entry) and **Lever map** (78 method tags against invsqrt, dqi and dfthcsos, each cell the outcomes tried: + positive, - negative, ? inconclusive, c correction). Screenshot: `docs/img/dashboard-lab.png`.

## Results

### Qualitative

The tab opens on invsqrt: the staircase shows the three promotions, and the table lists the pebbling, firing-fraction and SAT negatives next to them. The lever map shows at a glance that, for example, `qat` and `fit` have only been tried on dfthcsos and `decoder` only on dqi.

## Decision

Phase 1 of the plan (QCC-77) is done. Phase 2 (QCC-78): a per-circuit profile cached by sha256, a skyline of width over the Toffoli index, and an ours-versus-public comparison per module.

## Reproduce

`make dashboard`, tab "Circuit lab"; `make plots-readme` redraws the screenshot.

## Links

QCC-77, QCC-78.
