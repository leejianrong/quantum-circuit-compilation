---
id: 2026-12-07-dfthcsos-loader-probe-codesign
date: 2026-12-07
title: "dfthcsos loader probe: public batch 8 is a pure bilinear plan of 123 products on a table that is not generic; beating it needs table and loader co-design"
type: experiment
benchmark: dfthcsos
methods: [tensor-rank, loader-structure, co-design]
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

The [decode](2026-12-07-dfthcsos-public-loader-decode.md) left one question: is the public product count (123 on batch 8, against 241 for our planner) reachable by a better decomposition search on the same words, or does it come from the words themselves?

## Setup

`scripts/kmx_angle_forms.py`: classical simulation of the public circuit on the 1,219 valid addresses, testing the two control functions of every Toffoli against the span of the line functions (address bits, constant and the line ANDs) and the products so far. `scripts/dfthcsos_plane_ranks.py`: GF(2) rank of each plane's 76 x 15 cross matrix for all 15 batches of the public words.

## Results

### Quantitative

- Batch 8: all **123** direct products have both controls inside the line space (dimension 85); 78 of the ancilla products are pure line products too (4 use a word wire) [M]. So that batch is a plain bilinear plan with no chaining.
- Batch 0 (245 T) chains: 63 ancilla products and 69 direct products have a control that needs an earlier product, 29 direct products are pure [M].
- Plane ranks: in every batch the planes have GF(2) rank 15 (the maximum), except five rank-1 planes in the ten 205 to 214 T batches; the sum over planes of ceil(rank / 2) is 245 or 280, against 123 for the public batch 8 [M].
- Parameter count [I]: one product carries about 35 + 2 x 15 + 2 x 76 = 217 free bits; 30 full-rank planes of 76 x 15 bits need about 34,000 bits, so a generic table needs at least about 157 products. The public batch uses 123.

### Qualitative

The public table is therefore not generic with respect to its own loader: its words were moved so that the cross tensor lies in the low-dimensional family the circuit can produce (the public notes call it word-move polish with exact pricing). A better search on a fixed table cannot go below roughly the generic count, and our own tables are generic. The public table also sits on both error gates and the gap floor to 1e-10 ([table polish entry](2026-12-07-dfthcsos-table-polish-headroom.md)), so removing a product by further word moves would spend error budget that is not there.

## Decision

QCC-74 killed as a loader-only project (outcome negative). The remaining route is a joint fit that restricts the words to the product family during rounding, a research project of the size of the 7-bit fit that already failed (2026-11-28). Not started.

## Reproduce

`uv run python scripts/kmx_angle_forms.py angle_k_8.kmx` and `uv run python scripts/dfthcsos_plane_ranks.py`.

## Links

QCC-74, QCC-73, [decode](2026-12-07-dfthcsos-public-loader-decode.md).
