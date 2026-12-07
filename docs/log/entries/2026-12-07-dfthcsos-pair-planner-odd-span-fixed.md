---
id: 2026-12-07-dfthcsos-pair-planner-odd-span-fixed
date: 2026-12-07
title: "dfthcsos pair planner fixed for odd plane counts: plans the public words but needs 294 T against the public 245"
type: experiment
benchmark: dfthcsos
methods: [matroid-pairing, ANF-loader]
status: done
outcome: negative
commit: HEAD
prs: []
experiments: []
rows: []
studies: [docs/experiments/dfthcsos-stage2.md]
backfilled: false
licence_touched: true
---

## Question

The [previous entry](2026-12-07-dfthcsos-pair-planner-on-public-words.md) found that our pair planner could never plan the public 7-bit words, because 35 planes give an odd span (525). With that fixed, does the planner beat the public loader of batch 0 (245 Toffolis, 128 qubits)?

## Setup

`search_cuts` in `src/dfthcsos_gen/matroid.py` now adds one single cut first when `15 * planes - cuts` is odd, then pairs as before. New test `test_odd_plane_count_gets_a_plan_after_one_single_cut`. Batch 0 of the promoted package's words, J = 5, brot 7, no sign extension, 500 cut-search rounds (seed 0, 159 s; rounds are about 2.5 s while cuts are accepted, much faster once they fail), `scripts/dfthcsos_loader_compare.py`.

## Results

### Quantitative

- 91 cuts accepted, 214 paired products (from 262 with no cuts), plan found, and the built circuit passes the plane check [M].
- Our loader: **294 Toffolis, 126 qubits** against the public **245 T, 128 qubits**: 20% more Toffolis [M]. The 80 Toffolis outside the products are the ANF line ANDs for geometry (77 hi, 16 low monomials) at four low bits.
- The cut count was still rising slowly at 500 rounds (one product per accepted cut); the unary baseline is 1,217.

### Qualitative

Even with every product saved the ANF-lines design pays about 80 Toffolis for the monomial lines before any product, and the products need about 214 on 35 planes. The public loader reaches 245 in total, so it uses a different structure (it spends 51,907 instructions on 245 Toffolis, mostly CX). Closing a 49 Toffoli gap would need more than about 90 further cuts, and the cut count had not saturated, but even a perfect matroid design with 15 x 35 / 2 products cut in half would still pay the lines.

## Decision

Odd-span planner fix kept (tested). The pair planner does not beat the public loader on batch 0 and is not run on the other 14 batches. dfthcsos loader work is closed unless the public structure is read (its CX-heavy circuits are available to read) and a cheaper line scheme found. Outcome negative.

## Reproduce

`uv run python scripts/dfthcsos_loader_compare.py best/dfthcsos 0 500`.

## Links

QCC-16, [stage 2](../../experiments/dfthcsos-stage2.md), [previous entry](2026-12-07-dfthcsos-pair-planner-on-public-words.md).
