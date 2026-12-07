---
id: 2026-12-07-dfthcsos-table-polish-headroom
date: 2026-12-07
title: "dfthcsos public table sits on both error gates and the E_gap floor; polish headroom is 0.27% of lambda_eff at best, not pursued"
type: experiment
benchmark: dfthcsos
methods: [word-moves, table-polish]
status: done
outcome: negative
commit: HEAD
prs: []
experiments: []
rows: []
studies: [docs/experiments/dfthcsos-gap-2026-11-26.md]
backfilled: false
licence_touched: true
---

## Question

Can word moves from the public words lower `lambda_eff` (46.914 now) toward the 46.79 floor named in the public notes?

## Setup

The competition's `evaluate_words` on the words in `best/dfthcsos/submission.npz` (brot 7), via `Problem` in `scripts/dfthcsos_low_brot.py` (data only; 5.7 s per evaluation).

## Results

### Quantitative

error_1 = 0.0199999999 and error_2 = 0.0199999999 (gate 0.02), E_gap = 3.914898000 (floor 3.914898), Lambda = 283.057, lambda_eff = 46.9143 [M]. Both error gates and the gap floor are used up to about 1e-10.

### Qualitative

[I] Any gain needs word moves that first lower error_2 and error_1, then a weight refit that converts that slack into a lower Lambda. lambda_eff scales as the square root of Lambda at fixed E_gap, so the 0.27% to the 46.79 floor is a 0.54% cut in Lambda, and 0.27% on one of three benchmarks is about 0.09% on the geometric mean. Each exact evaluation costs 5.7 s, and the earlier lattice search (`scripts/dfthcsos_lattice.py`) was negative at 8 bits.

## Decision

Closed as not worth the machine time this round (outcome negative by cost-benefit, not by a failed search). Reopen only if a cheap gradient for the polish exists.

## Reproduce

`QCC_DATA=$PWD/data uv run python` with `Problem(Path("best/dfthcsos"), 7)` and `evaluate_words(pb.inp, pb.npz["angle_words"], pb.edges, 7)`.

## Links

QCC-75, [7-bit negative](2026-11-28-dfthcsos-7bit-negative.md).
