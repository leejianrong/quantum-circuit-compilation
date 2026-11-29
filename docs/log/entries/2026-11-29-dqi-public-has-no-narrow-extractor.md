---
id: 2026-11-29-dqi-public-has-no-narrow-extractor
date: 2026-11-29
title: "DQI: the public 141f02ac is cheaper on both sides of the scan (-33k forward, -32k return) and has no narrow in-place extractor; fixed4 spends 157k T in one"
type: experiment
benchmark: dqi
methods: [phase-split, working-set]
status: done
outcome: positive
commit: 4c5215a
prs: []
experiments: []
rows: [141f02ac, 599cb515]
studies: [docs/experiments/dqi-70x-study.md]
corrects: []
backfilled: false
licence_touched: true
---

## Question

After [the E-phase correction](2026-11-29-dqi-e-phase-not-the-gap.md): where in the E-independent arithmetic does the public `141f02ac` save the 64k Toffolis, and does it replace mirror returns by measurement plus fixups?

## Setup

`scripts/kmx_phase_split.py` over the text of both circuits. The scan is the interval of Toffoli-class gates under an E-derived condition; T before it is the forward pass, T after it the return. Along the Toffoli index we count HMR, Z, CZ and CX, and the number of distinct target qubits per slice. Static, nothing verified.

## Results

### Quantitative

| T (static) | `fixed4` | `141f02ac` | difference |
|---|---:|---:|---:|
| forward (before the scan) | 159,873 | 126,877 | -32,996 |
| scan (E-conditioned) | 45,045 | 44,275 | -770 |
| return (after the scan) | 179,844 | 147,819 | -32,025 |

The public circuit is cheaper by 20.6% forward and 17.8% on the return, so the saving is not specific to the return [M]. Working set: in windows of 1,000 Toffolis, `fixed4` has 201,762 T in windows whose gates target at most 40 distinct qubits (the scan, at 10 targets, plus 156.7k of the narrow in-place extractor, 33 targets: T 12k to 72k forward and 313k to 372k on the return, which is our extract forward 73.9k and return 83.2k). The public circuit has 58,000 such T (44k of them the scan) and 261k T in windows of 40 to over 400 targets, up to 890 [M]. Fixup density is also different: the public file has 5 to 10 times more `Z` and `CZ` per thousand Toffolis in its wide phases.

### Qualitative

The two circuits are different algorithms, not one design with leaner passes. Ours is the D70 pipeline with a narrow extractor (157k of 385k T, 41%) and wide synthesis and outer stages. The public one has no extractor-shaped phase; its forward 127k and return 148k are spread over wide working sets with heavy measurement-based fixups. That explains why moving stage by stage from `fixed4` (the adaptive-gauge scan, 0.2%) cannot close the gap, and why a public circuit of the D70 line (`a31716fa`) matches `fixed4` stage by stage.

## Decision

The next useful step is understanding the public algorithm, not tuning ours. Candidates in order of cost: (1) read the lineage notebooks that describe it (the 25-218 notebook credits the 900-qubit decoder to a different author than the D70 line; text only); (2) identify its stages by qubit lifetimes (the wide forward phase, the roughly 60k T before the first fixup-free window), and test whether our existing own derivations (`src/dqi_gen/cayley.py`, `bezout.py`, `thiele.py`) give a forward pass of that shape. No Kaggle run is justified until a stage design exists.

## Reproduce

`python scripts/kmx_phase_split.py TEXT out.json 32` on the text of `best/dqi/dqi.kmb` and `fixed4.kmb`; the narrow-window counts are 1,000-T windows of distinct CCX targets (CCZ and CSWAP by first operand).

## Links

QCC-19, QCC-63, [E-phase correction](2026-11-29-dqi-e-phase-not-the-gap.md).
