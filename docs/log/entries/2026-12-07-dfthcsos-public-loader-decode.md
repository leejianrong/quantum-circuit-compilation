---
id: 2026-12-07-dfthcsos-public-loader-decode
date: 2026-12-07
title: "dfthcsos public loaders: 82 line ANDs plus 96 to 123 direct products on a CX-mixed address register; the product count is far below our planner's"
type: experiment
benchmark: dfthcsos
methods: [static-analysis, loader-structure]
status: done
outcome: inconclusive
commit: HEAD
prs: []
experiments: []
rows: []
studies: [docs/experiments/dfthcsos-stage2.md]
backfilled: false
licence_touched: true
---

## Question

Our pair planner needs 294 Toffolis on batch 0 against the public 245. How do the public `angle_k` circuits spend their Toffolis?

## Setup

`scripts/kmx_angle_roles.py` (static, text of `best/dfthcsos/angle_k_<k>.kmb` read as data): CCX classified by control and target class (S = selection q0..10, W = word registers, A = ancillas), plus HMR, CZ and CX counts per class pair. Batches 0, 1, 7 (about 240 T) and 8 (205 T).

## Results

### Quantitative

- Toffolis per batch run from 205 to 245 (total 3,307 over 15 batches); two families: five batches at 240 to 245 with about 53k instructions, ten at 205 to 214 with about 30k [M].
- Batch 8 (205 T): 82 CCX that create an ancilla (first use), 25 AA, 27 AS and 26 SS onto ancillas, 4 SW, and **123 SS>W** (two controls on the address register, target a word bit); 82 HMR; CZ 82 and no Z [M].
- Batch 0 (245 T): 147 CCX onto ancillas (82 first uses) and 98 onto word bits; 147 HMR; 8,293 CZ and 1,449 Z for the phase fixups [M].
- CX is dominant: about 21k to 30k are ancilla-to-selection (`A>S`) and 1.2k to 2.9k word-to-word. The selection qubits are rewritten as linear combinations of the address bits and of earlier ancilla products before each product [M].
- Our planner (300 rounds, 33 cuts) on batch 8: 241 paired products, 321 T, against the public 205 T with **123** products on the same words [M]. On batch 0 (500 rounds) it needed 214 products and 294 T [M].

### Qualitative

[I] The 82 ancilla ANDs match our own ANF monomial lines (about 80). The difference is the product count: 123 on batch 8 against 214 for us, with the public circuits recombining the selection register by CX (and word bits as controls, `W>S`) so each Toffoli multiplies two forms drawn from a changing basis. Our design fixes the forms as hi/low monomials and uses cuts to shrink the span of the cross tensor from 525; it reaches 214. The public product count is about half ours on the same words, so the public search finds a much smaller decomposition of the cross tensor than our greedy cut search does. Whether that is exact rank structure or use of don't-care rows is not known.

## Decision

The scheme is named (line ANDs, then a product sequence of affine forms on a CX-mixed register, measured out with CZ fixups). Beating 205 to 245 per batch needs a new optimiser for the product part. QCC-74 is re-scoped to a bounded feasibility probe on the cross tensor rank.

## Reproduce

`uv run python scripts/kmx_angle_roles.py angle_k_8.kmx` after `Circuit.from_file(...).to_file(...)`.

## Links

QCC-73, QCC-74, [odd-span fix](2026-12-07-dfthcsos-pair-planner-odd-span-fixed.md).
