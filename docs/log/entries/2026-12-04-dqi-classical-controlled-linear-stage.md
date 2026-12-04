---
id: 2026-12-04-dqi-classical-controlled-linear-stage
date: 2026-12-04
title: "DQI: the public 141f02ac runs a classically controlled in-place linear stage on the syndrome registers (462k conditioned CX in its first 40k T, 20.5M conditioned bit ops); fixed4 has none"
type: experiment
benchmark: dqi
methods: [conditioned-gates, linear-form-tracking]
status: done
outcome: positive
commit: 0eece3d
prs: []
experiments: []
rows: [141f02ac, 599cb515]
studies: [docs/experiments/dqi-70x-study.md]
corrects: []
backfilled: false
licence_touched: true
---

## Question

[The previous entry](2026-12-03-dqi-kernel-run-lengths.md) proposed rewriting the public Toffoli controls as linear forms of the syndrome bits. Does that work, and what does the rest of the public circuit do around its Toffolis? Static only; nothing built or verified.

## Setup

Linear-form tracking: each wire held a GF(2) form over the 840 input bits plus one fresh variable per Toffoli, through CX, SWAP, X, R and HMR (script not kept). Then `scripts/kmx_cond_gates.py` over the text of `best/dqi/dqi.kmb` and `fixed4.kmb`: per 40,000 Toffolis the conditioned and unconditioned count of every op (conditioned means an inline `if bN` or inside a PUSH/POP condition), and for the first 40,000 T the control and target classes of the conditioned CX.

## Results

### Quantitative

Linear-form tracking failed [M]: in the public circuit 556,967 fresh variables arise in the first 80,000 T, because 477,062 CX are conditioned and a conditioned write cannot be tracked as a linear form; only the first 5,000 T had pure controls (42 of 4,997 CCX), in both circuits. Dropped.

Conditioned gates, whole circuit [M]:

| conditioned op | public 141f02ac | fixed4 |
|---|---:|---:|
| BIT_INVERT | 20,506,191 | 3,677,237 |
| BIT_STORE0 | 1,963,986 | 54,196 |
| CX | 3,994,198 | 922,587 |
| SWAP | 400,441 | 258,513 |
| CZ | 1,771,296 | 539,622 |
| Z | 403,839 | 44,543 |
| CCX (the scan) | 44,999 | 45,687 |

In the first 40,000 T the public circuit has 14,943,006 conditioned BIT_INVERT, 1,960,872 BIT_STORE0, 462,180 conditioned CX and 138,149 conditioned CZ; `fixed4` has 1,672 BIT_INVERT and no conditioned CX before T=120,000. Those 462,180 CX are 357,644 S-to-S, 59,160 S-to-ancilla, 35,488 ancilla-to-S and 9,888 ancilla-to-ancilla, on only 160 distinct targets and 2,412 distinct (control, target) pairs; one pair is repeated 666 times [M].

### Qualitative

Few pairs repeated many times is what a conditioned GF(2)-linear map looks like: classical bits derived from the measured `E` select which CX of a fixed network fire, and the network acts in place on the syndrome registers. A conditioned CX costs no Toffoli, and the classical network (20.5M bit ops) is free in T, so any step of the decoder that is a multiplication or linear map by a quantity known classically can be done at no T cost [I]. `fixed4` spends Toffolis in an extractor instead (156.7k T). This is consistent with the two earlier entries: the E-conditioned Toffoli scan is equal in both circuits, and the saving is in the unconditioned T; it adds that the public circuit's classical front end is also a quantum-state preparation stage. It does not yet show which linear map is applied, only that the stage exists, where it is, and that the data it moves is S to S.

## Decision

1. Next: for the 160 targets, accumulate the CX network per condition pattern and read it as a 12 by 12 GF(2) matrix per S register, to test whether each is multiplication by a GF(4096) element derived from `E` (rank 12, field-structured).
2. If so, a decoder step in our generator could take the same free form; any such design is tested for equality offline before a Kaggle build.
3. No Kaggle run, promotion or submission is affected.

## Reproduce

`python scripts/kmx_cond_gates.py TEXT out.json 40000 40000` on the text of `best/dqi/dqi.kmb` and `fixed4.kmb`, about 2 minutes each.

## Links

QCC-19, QCC-63, [kernel run lengths](2026-12-03-dqi-kernel-run-lengths.md), [E phase](2026-11-29-dqi-e-phase-not-the-gap.md).
