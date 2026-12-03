---
id: 2026-12-03-dqi-kernel-run-lengths
date: 2026-12-03
title: "DQI: 79% of fixed4's CCX sit in two register-level kernels (runs of 42 and 99); the public 141f02ac has 3% there and 70% as single gates, with the same 9-gate block count"
type: experiment
benchmark: dqi
methods: [register-flow, run-lengths]
status: done
outcome: positive
commit: 6d2e6d4
prs: []
experiments: []
rows: [141f02ac, 599cb515]
studies: [docs/experiments/dqi-70x-study.md]
corrects: []
backfilled: false
licence_touched: true
---

## Question

Follow-up to [the in-place finding](2026-11-29-dqi-public-works-in-place-on-s.md): which syndrome registers feed which target registers in the public circuit, and does the Toffoli stream show multiplier-shaped blocks? Static only; nothing built or verified.

## Setup

`scripts/kmx_s_register_flow.py` maps each wire to its register S0..S69 (or ancilla) and classifies every CCX by (control register pair, target register). A run is consecutive CCX with the same triple; a run is the footprint of one bilinear block (a schoolbook GF(2^12) product would be 144). Run on the text of `best/dqi/dqi.kmb` and `fixed4.kmb`. CCZ and CSWAP are not in the runs (public 7.6k, fixed4 19.5k of the static T).

## Results

### Quantitative

CCX by run length [M]:

| run length | public 141f02ac | fixed4 |
|---|---:|---:|
| 1 | 216,453 (70%) | 4,329 (1%) |
| 2 to 8 | 14,618 | 182 |
| 9 | 36,756 (12%) | 37,323 (10%) |
| 10 to 41 | 11,549 | 16,075 |
| 42 | 7,518 (2%) | 154,476 (42%) |
| 43 to 98 | 19,947 | 11,525 |
| 99 | 1,584 (1%) | 136,224 (37%) |
| 100 and over | 2,986 | 5,171 |
| all CCX in runs | 311,411 | 365,305 |
| number of runs | 227,808 | 14,806 |

Distinct register triples per 10,000 Toffolis: `fixed4` 60 to 230, the public circuit 4,800 to 8,300 outside its scan (63 inside it, as `fixed4`). The scan is again identical in both. The 42-runs in `fixed4` are the narrow extractor (156.7k T found earlier).

### Qualitative

`fixed4` is made of two register-level kernel families (42 and 99 Toffolis per register triple, 290.7k CCX, 80% of its CCX) plus a 9-gate block. The public circuit has the same 9-gate block count (4,084 vs 4,147 runs, about 37k CCX), but its other products are not grouped by register at all: 216k CCX are runs of one. So the public circuit does not compute with the registers as units; its Toffolis combine wires that were first mixed. That is [I] and consistent with a CX-conjugated basis, where Toffoli controls are linear forms and the S wires have been rewritten in place. Its total of 311k CCX against 365k means the 291k of `fixed4` kernels is replaced by about 230k of bit-level gates (the single-gate runs and the 2 to 98 runs), about 60k fewer, which matches the 64k E-independent excess measured earlier [I].

## Decision

1. The register view cannot name the public arithmetic. Next, to see it, track each wire's GF(2)-linear form through the CX gates (the basis change) and re-express the Toffoli controls in the original syndrome bits; the result should show whether the single-gate runs are one rank-1 term each of a low-rank multiplication or squaring tensor.
2. The 99-run and 42-run kernels of `fixed4` are what that would replace; a candidate rank-based kernel would be tested for equality against our field arithmetic offline before any Kaggle build.
3. No Kaggle run, promotion or submission is affected.

## Reproduce

`python scripts/kmx_s_register_flow.py TEXT out.json 10000` on the text of `best/dqi/dqi.kmb` and `fixed4.kmb`, about 2 minutes each.

## Links

QCC-19, QCC-63, [in-place finding](2026-11-29-dqi-public-works-in-place-on-s.md).
