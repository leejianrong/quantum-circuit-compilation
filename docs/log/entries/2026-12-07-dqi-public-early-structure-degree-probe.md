---
id: 2026-12-07-dqi-public-early-structure-degree-probe
date: 2026-12-07
title: "DQI: the public circuit starts with a global CX mixing of the syndrome, then Toffolis of linear forms into a few accumulators; two rounds describe its structure but do not give a stage design"
type: experiment
benchmark: dqi
methods: [classical-simulation, degree-probe]
status: done
outcome: inconclusive
commit: 893f1bb
prs: []
experiments: []
rows: [141f02ac]
studies: [docs/experiments/dqi-70x-study.md]
corrects: []
backfilled: false
licence_touched: true
---

## Question

Fixed budget of two rounds (owner decision 2026-12-04): can the function computed by an early window of the public circuit's unconditioned arithmetic be extracted well enough to name the algorithm? Classical simulation only; nothing built or verified.

## Setup

`scripts/kmx_degree_probe.py` runs `best/dqi/dqi.kmb` as a bit-parallel classical simulation (permutation gates; R and HMR reset the wire, HMR results random; the conditioned bit network evaluated for one fixed random E; the 840 syndrome wires random, others 0). Degree mode: 8,192 lanes (two random base points, 12 random directions, all 4,096 corners) give each wire's algebraic degree in the syndrome bits (largest j with a nonzero j-th derivative, capped at 12). Support mode: 1,120 lanes (70 groups of 16: one register's 12 bits randomised) give how many syndrome registers each wire depends on. Round 2 read the first 40 Toffolis and the gates between them.

## Results

### Quantitative

Degree of syndrome wires (S) and other wires [M]:

| Toffolis done | S wires of degree 0 / 1 / 2 or more | other wires |
|---|---|---|
| 5 to 50 | 212 to 216 / 626 to 628 / 0 | degree 1 to 4 |
| 100 | 216 / 623 / 1 (degree 12) | 22 of degree 0, 9 of degree 1 or 2, 14 of degree 10 to 12 |
| 500 | 213 / 595 / 32 (degrees 10 to 12) | up to degree 12 |
| 1,000 | 187 / 564 / 89 | up to degree 12 |
| 10,000 | 64 / 20 / 756 (153 of degree 11, 553 of 12 or more) | 60 of degree 10 to 12 |
| 126,000 (end of forward pass) | all 840 of degree 8 or more | all 60 |

At 200 Toffolis, 40 syndrome wires and 48 ancillas already depend on 66 to 68 of the 70 registers; at 25 Toffolis, 24 syndrome wires depend on 66 and 16 ancillas on 68. With the cap at 8 (a separate run), from 200 to 1,000 Toffolis every wire has degree 0, 1 or 8 or more: none has degree 2 to 7. By 10,000 Toffolis no syndrome wire is unchanged [M].

First 40 Toffolis: 8,016 CX come before the first one; between the first 40 there are 12,268 CX and 4,352 Z. The controls are wires that originated in the syndrome registers (names like S33.5, S10.0, S54.4) and the targets are a handful of ancillas (`q2`, `q5`, `q7`, `q9`, `q98`, `q837`, `q30`). Consecutive Toffolis with different controls are separated by 650 to 850 CX; a follow-up Toffoli on the same controls into another target by 3 to 19 CX [M].

### Qualitative

The early window is a bilinear evaluation: the syndrome wires are first mixed by a large CX network; each Toffoli then multiplies two wires that hold linear forms of the syndrome, and the product is XORed into one of a few accumulator ancillas; the 650 to 850 CX between Toffolis switch the two controls to the next pair of linear forms. Degree 2 at 5 to 50 Toffolis matches this, and the sharp rise to 10 to 12 by 100 to 500 means accumulators are then reused as controls, so products are chained [I]. This is the reverse of our `fixed4`, whose Toffolis are fixed 42- and 99-sized register-level kernels. It also fits the finding that the public circuit has 70% single-gate runs and thousands of register triples per window, since the controls are mixed forms. It does not identify the decoder step, the field basis, or the number of rank-1 terms per product; those need the quadratic form of an accumulator, which this budget did not reach.

## Decision

Budget spent. Recommendation to the owner, not acted on: park DQI. Reproducing the public circuit's economy needs a Toffoli-count optimiser for sums of products of linear forms (choose the forms to minimise terms, CX traversals for free), not a tweak of our generator, and the algorithm the forms compute is still unnamed. If the owner wants a third round, the next step is polarisation of an accumulator at about 25 Toffolis (second differences over all pairs of syndrome bits, 840 choose 2 lanes) to read its quadratic form and its rank. No Kaggle run, promotion or submission is affected.

## Reproduce

`python scripts/kmx_degree_probe.py TEXT out.json 1 200,500,1000,2500,5000,10000` (degree mode, about 90 s) and the same with `support` appended (about 1 min), on the text of `best/dqi/dqi.kmb`.

## Links

QCC-19, QCC-63, [conditioned blocks](2026-12-04-dqi-conditioned-blocks-are-phase-synthesis.md), [kernel run lengths](2026-12-03-dqi-kernel-run-lengths.md).
