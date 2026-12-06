---
id: 2026-12-07-dqi-parked-reproduction-plan
date: 2026-12-07
title: "DQI parked by owner decision; reproduction plan written: read the terms, name the map, then build a product-term optimiser"
type: decision
benchmark: dqi
methods: [planning]
status: done
outcome: n/a
commit: dc61c52
prs: []
experiments: []
rows: [141f02ac, 599cb515]
studies: [docs/experiments/dqi-public-reproduction-plan.md]
corrects: []
backfilled: false
licence_touched: false
---

## Question

After the two-round budget on the public circuit's early arithmetic ([degree probe](2026-12-07-dqi-public-early-structure-degree-probe.md)), what should DQI do next, and what would reproducing the public circuit need?

## Setup

Owner decision 2026-12-07: park DQI and document what reproduction needs. Sources are our own entries of 2026-11-28 to 2026-12-07 (nine entries, eleven scripts); no new measurement.

## Results

### Quantitative

None new. The plan in `docs/experiments/dqi-public-reproduction-plan.md` has five work packages. The first two (read the Toffoli terms as linear-form triples; name the map by recovering the field basis) are cheap and carry the kill criterion: if the public terms per product equal our kernel sizes (42, 99, 144), the saving is not rank and the plan stops [I]. The third is a product-term optimiser (rank-1 decompositions of the field product, scheduled with free CX networks); the fourth is the return pass with measurement fixups; the fifth is integration and Kaggle verification.

### Qualitative

`best/dqi` already holds the public circuit, so reproducing it moves the hosted score by nothing; only beating 79.44 does, at r^(1/3) on the geometric mean for a DQI ratio gain of r [I].

## Decision

DQI is parked. Pick it up from the plan if there is a concrete lead (a public description of the algorithm, or spare capacity for work package 1). No Kaggle run, promotion or submission is affected.

## Reproduce

Read `docs/experiments/dqi-public-reproduction-plan.md`.

## Links

QCC-19, QCC-63, [degree probe](2026-12-07-dqi-public-early-structure-degree-probe.md).
