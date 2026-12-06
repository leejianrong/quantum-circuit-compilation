---
id: 2026-12-07-dfthcsos-pair-planner-on-public-words
date: 2026-12-07
title: "dfthcsos: our matroid pair planner cannot plan the public 7-bit words at all: 35 planes per batch gives an odd span of 525, and it only pairs"
type: experiment
benchmark: dfthcsos
methods: [loader, matroid-planner]
status: done
outcome: inconclusive
commit: 284b78f
prs: []
experiments: []
rows: [aa9b2f60]
studies: [docs/experiments/dfthcsos-gap-2026-11-26.md, docs/experiments/dfthcsos-stage2.md]
corrects: []
backfilled: false
licence_touched: true
---

## Question

The 7-bit route to our own table is closed ([7-bit negative](2026-11-28-dfthcsos-7bit-negative.md)), but the loader is an independent lever (public loaders about 1.9x cheaper than ours at the same output width). Can our matroid pair planner (`src/dfthcsos_gen/matroid.py`) plan a loader for the public package's own 7-bit words and come near the public count? Nothing was verified.

## Setup

`scripts/dfthcsos_loader_compare.py best/dfthcsos 0 20` on the words of the promoted package `aa9b2f60` (read as data: 1,219 rows by 75, values 0 to 127, so genuine 7-bit words with no sign extension). Deltas for J=5, batch 0; `sign_ext=False`, four low bits; 20 rounds of `search_cuts`, then `plan_products`. The same run was first tried with 100 rounds (no plan) and 600 rounds (killed at the 25-minute limit with no output, before the line printed).

## Results

### Quantitative

Batch 0: 35 live planes; the cut search found 0 cuts in 20 rounds and took 253 s, about 12 s per round; `plan_products` returned no plan, so no loader was built [M]. The public circuit `angle_k_0.kmb` has 245 Toffoli-class gates and 128 qubits [M]. The cause is not the number of rounds: for batches 0, 1, 7 and 14 the span of the candidate pair vectors (no cuts) has dimension 525 = 15 x 35, which is odd, in every case [M]. `parity.perfect_matching` returns `None` when the span dimension is odd (`parity.py`, `if dim % 2`), and `search_cuts` adds cuts two at a time, so the parity never changes [V: our own code]. With 600 rounds the run was killed at the 25-minute limit with no output; that is the same failure, slowly.

### Qualitative

Our planner was written for the cases we had: 8 bits with J=13 (104 planes) or 11 bits with 3 words, all even. A 7-bit word with J=5 gives 35 planes per batch, odd, so the pairing logic has no solution. The fix is an unpaired product (one Toffoli with a single rank-one term, or one extra cut that changes the parity), not more search. The public loader reaches 245 for batch 0; how close a corrected planner gets is unknown, and the 12 s per round (Python `parity_rank` and matching in each round) is a second, separate speed problem [I].

## Decision

1. Not pursued further in this entry. If the loader lever is taken up: (a) allow one unpaired product in `plan_products` and `build_pair_loader`, with a unit test on odd-plane data; (b) speed one cut-search round (vectorise or compile the GF(2) rank work); (c) run the 15-batch comparison with 200 or more rounds against the public per-circuit counts.
2. Expected size is small: a loader equal to the public one changes nothing in `best/`, and each 1% of the angle Toffolis (6,714 of 13,214 T) is about 0.5% of T [I]. It pays only if the planner finds fewer products than the public loaders, which are at the counting bound of their architecture for about half of the circuits ([syed decode](../../experiments/dfthcsos-syed-decode.md)).
3. No Kaggle run, promotion or submission is affected.

## Reproduce

`CUDA_VISIBLE_DEVICES= uv run python scripts/dfthcsos_loader_compare.py best/dfthcsos 0 20` (about 4 minutes).

## Links

QCC-16, [gap breakdown](../../experiments/dfthcsos-gap-2026-11-26.md), [loader exact synthesis](2026-11-24-loader-exact-synthesis-infeasible.md).
