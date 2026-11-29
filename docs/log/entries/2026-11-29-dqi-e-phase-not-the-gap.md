---
id: 2026-11-29-dqi-e-phase-not-the-gap
date: 2026-11-29
title: "DQI: the E-dependent phase work costs the same in fixed4 and the public circuit (45.0k against 44.3k T); the 64k of the 65.8k gap is in the E-independent arithmetic"
type: correction
benchmark: dqi
methods: [dataflow, condition-taint]
status: done
outcome: correction
commit: 21f94fe
prs: []
experiments: []
rows: [141f02ac, 599cb515]
studies: [docs/experiments/dqi-70x-study.md]
corrects: [2026-11-28-dqi-fixed4-vs-public-profile]
backfilled: false
licence_touched: true
---

## Question

The 2026-11-28 entry inferred that the public `141f02ac` replaces Toffolis by classical computation on the `E` bits (its 20M-instruction prefix) in the `M`-dependent phase. Does the dataflow support that, and where does `fixed4` spend Toffolis on the `M` phase?

## Setup

Static passes over the text of both circuits (`scripts/kmx_cond_taint.py`, `scripts/kmx_cond_support.py`, about 3 minutes each). Each classical bit gets a dependency mask (input `E` bit, HMR result, derived from `E` by BIT ops), propagated through `BIT_INVERT`, `BIT_STORE` and conditions; every quantum gate is counted under the mask of its condition stack. `E_j` is the 12-bit register `b12j..b12j+11`. Nothing was run in the verifier.

## Results

### Quantitative

| Toffoli-class gates by condition | `fixed4` | `141f02ac` |
|---|---:|---:|
| under an `E`-derived condition (the `M` phase) | 45,045 (40,950 CCX + 4,095 CCZ) | 44,275 (40,250 CCX + 4,025 CCZ) |
| under an HMR-only condition | 7,711 | 6,732 |
| unconditioned | 332,006 (319,622 CCX + 12,384 CSWAP) | 267,964 (267,275 CCX + 689 CCZ) |

Total T is 384,762 against 318,971. The `M`-phase work differs by 0.8k of the 65.8k gap, the HMR-only gates by 1.0k, and the unconditioned arithmetic by 64.0k (12.4k of it the CSWAP) [M].

What the conditions depend on: every one of the 44,275 `E`-conditioned gates of the public circuit depends on 2,048 to 4,095 `E` registers. In `fixed4`, 40,951 of 45,045 depend on one register (the position's own `E_j`) and about 4,094 on a growing prefix of registers (one per position, supports 1 to 4,095) [M]. Conditional `Z`/`CZ` under `E`: the public file has 4,544 `Z` (4,532 touches on the 840 syndrome qubits, 821 distinct qubits) and 43,163 `CZ`; `fixed4` has 0 `Z` and 40,950 `CZ`, 45,045 touches on syndrome qubits.

### Qualitative

The prefix is real classical work (440,870 derived bits, 20M instructions) and changes how the scan's gates are conditioned (global quantities instead of per-position bits), but it does not change what the scan costs: 10.8 against 11 Toffolis per position. The earlier inference that the classical prefix replaces Toffolis in the `M` phase is wrong; the 404k conditional `Z` of the public file are HMR-conditioned fixups, and that is where its design differs from ours. [I] The saving is in the E-independent forward and return arithmetic, helped by a larger use of measurement-based fixups (398k `Z`, 1.73M `CZ` under HMR conditions against 44.5k and 0.50M in `fixed4`).

## Decision

Stop looking at the `E` prefix. Next: split the E-independent T of the public circuit by role (forward against return, extractor against synthesis against outer) using qubit lifetimes and the conditional-fixup density, and compare with our ledger (extract 157k, synthesis 65.5k, outer+finish 123.7k). Candidate lever to test first: where we pay mirror Toffolis for returns that the public circuit replaces by HMR plus fixups.

## Reproduce

`kickmix.Circuit.from_file(f).to_file(txt)`, then `python scripts/kmx_cond_taint.py txt out.json` and `python scripts/kmx_cond_support.py txt out.json`.

## Links

[Corrected entry](2026-11-28-dqi-fixed4-vs-public-profile.md), QCC-19, QCC-63.
