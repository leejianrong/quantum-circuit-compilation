---
id: 2026-12-04-dqi-conditioned-blocks-are-phase-synthesis
date: 2026-12-04
title: "DQI: the public circuit's conditioned CX blocks compose to the identity on the syndrome wires and sit around single CZ gates; they are free phase synthesis, not a multiplication stage"
type: correction
benchmark: dqi
methods: [classical-simulation, linear-form-tracking]
status: done
outcome: negative
commit: c057f8f
prs: []
experiments: []
rows: [141f02ac]
studies: [docs/experiments/dqi-70x-study.md]
corrects: [2026-12-04-dqi-classical-controlled-linear-stage]
backfilled: false
licence_touched: true
---

## Question

[The previous entry](2026-12-04-dqi-classical-controlled-linear-stage.md) read the public circuit's 462k conditioned CX in the first 40k T as an E-controlled GF(2)-linear map on the syndrome registers, possibly field multiplications that replace our Toffoli extractor. Does the firing network show that? Static and classical simulation only; nothing built or verified.

## Setup

`scripts/kmx_cond_sim.py` evaluates the classical bit network of `best/dqi/dqi.kmb` with random input E bits and random HMR results (seeds 1 and 2) and records every conditioned CX, SWAP, CZ and Z that fires, in order, with the Toffoli index. Fired CX and SWAP between two syndrome wires between consecutive Toffolis were composed into a GF(2) matrix over the 840 syndrome wires. The random E is not a valid error pattern, so this tests structure, not values.

## Results

### Quantitative

About half of the conditioned CX fire: 230,624 (seed 1) and 218,019 (seed 2) conditioned CX and SWAP in the first 60,000 T [M]. They are not spread out: there are only 11 blocks of 5,600 to 35,200 fired gates between two consecutive Toffolis, ten of them at T=25,933 to 28,337 (every 267 T) and one at T=48,029, in both seeds [M]. The blocks differ between seeds (none identical), so they depend on E. Each block composes to the identity on the 840 syndrome wires: no row changed, rank 840, in all 22 blocks [M]. Inside the largest block (T=28,070, seed 1, 36,072 gates) the order is a CX run of 26, then CX runs of 52 to 56 each followed by exactly one CZ between two syndrome wires, 1,702 runs in all. To T=28,100 seed 1 fires 203,548 CX, 55,307 CZ and 11,841 Z [M].

### Qualitative

This refutes the multiplication reading. A block that is the identity on the syndrome wires is a conjugation: a CX chain that moves between linear forms of the syndrome bits, a CZ on two of those forms, and the chain back. That is phase synthesis of an E-dependent quadratic form on the syndrome bits (each CZ between two parities is a rank-1 term of the form), costing CX and CZ and no Toffoli [I]. So the public circuit's classical front end builds the E-dependent phase for free; it does not do arithmetic that our extractor does with Toffolis. The unconditioned Toffoli arithmetic, where the 64k T gap lies, is untouched by this finding, and `fixed4` also builds a conditioned phase (539k conditioned CZ), only without CX basis changes. The previous entry's decision 1 and its "free multiplication" reading are withdrawn; its counts are unchanged. Identity was tested on syndrome-to-syndrome CX and SWAP only; CX with ancilla ends were not applied.

## Decision

1. DQI conditioned stage: closed as a source of T saving. No further work on it.
2. Open: the unconditioned Toffoli arithmetic of the public circuit (268k T against our 332k) has no description anywhere in `public/` and its wires are mixed. The remaining static route is to extract the function a window of it computes, by running the reversible part on random classical inputs, and to compare that with candidate field algorithms; that is a long effort with uncertain payoff, so it is a decision for the owner whether to continue.
3. No Kaggle run, promotion or submission is affected.

## Reproduce

`python scripts/kmx_cond_sim.py TEXT out.json 1 60000` on the text of `best/dqi/dqi.kmb`, about 3 minutes; compose the fired CX and SWAP of one T index over the 840 syndrome wires.

## Links

QCC-19, QCC-63, [conditioned linear stage](2026-12-04-dqi-classical-controlled-linear-stage.md).
