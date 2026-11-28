---
id: 2026-11-28-dqi-fixed4-vs-public-profile
date: 2026-11-28
title: "DQI: the public 141f02ac saves 65.8k Toffolis against fixed4 with no CSWAP and a 20M-instruction classical prefix on the E registers"
type: experiment
benchmark: dqi
methods: [circuit-index, profile-diff]
status: done
outcome: positive
commit: 2c6f2b6
prs: []
experiments: []
rows: [141f02ac, 599cb515]
studies: [docs/experiments/dqi-70x-study.md]
corrects: []
backfilled: false
licence_touched: true
---

## Question

Where does the 17% Toffoli gap between our `fixed4` (`599cb515`) and the public `best/dqi` (`141f02ac`) sit, and does the public circuit use a different mechanism, not just a leaner copy of ours?

## Setup

`bench index --bench dqi` on both files (static, local; no verifier run), module profiles from the explorer, our stage ledger from `analysis/numbers/dqi.json`, and the `E` register definition in the official verifier (`data/verifiers/dqi/verify_submission_dqi.py`: `E0..E4094` are classical MBUC outcome bits that hold `M` on input; score is `rep_factor * Q^2 * T`).

## Results

### Quantitative

| | `fixed4` | `141f02ac` |
|---|---:|---:|
| qubits (peak) | 889 | 900 |
| Toffoli-class T (CCX + CCZ + CSWAP) | 384,762 (365,309 + 7,069 + 12,384) | 318,971 (312,254 + 6,717) |
| instructions | 37.9M | 69.8M |
| HMR / CZ / Z | 72k / 540k / 45k | 81k / 1.77M / 404k |
| first Toffoli after | 0.4M instructions | 20.0M instructions |

Our stage ledger (static T): extract 73.9k forward and 83.2k return, synthesis 28.0k and 37.6k, outer 57.2k forward and 58.4k return, finish 1.7k and 6.3k, scan 45.0k. The public circuit's 24 explorer modules do not line up with these stages (it is not a mirror-image circuit: about 127k T before its second-half modules and 192k after). Its first module is 20.0M instructions of `BIT_INVERT` (14.9M) and `BIT_STORE0` (4.6M) with 3 CCX: XOR/AND chains over the input bits `E` (the first of them read `b11, b10, b9, ...`) that produce 440,870 derived classical bits, which later modules use as conditions (711k `PUSH_CONDITION`, 404k `Z`) [M].

### Qualitative

The excess is 12.4k of CSWAP (the S5 finding, absent in the public file), 53k of CCX and 0.35k of CCZ. [I] The public design moves work onto the classical bits for free: the phase corrections that depend on `M` are computed classically and applied by conditional `Z` and `CZ` (module M22: 213k `Z`, 174k pushes, 1.7M bit inversions), where we spend Toffolis. This is a different mechanism, which is why the adaptive-gauge scan (0.2%) cannot close the gap.

## Decision

First experiment: decode what the 20M-instruction prefix computes (a dataflow of derived bits back to `E`) and which quantum registers its conditional `Z`/`CZ` gates touch, then compare with where `fixed4` pays Toffolis for the `M`-dependent phase. Any generator change is built and verified on Kaggle only.

## Reproduce

`uv run bench index --bench dqi best/dqi/dqi.kmb` and the same on `fixed4.kmb` (`~/qcc-fits/kaggle-new/leejianrong__qcc-dqi-gen/`); op mixes in `out/circuit-index/<sha8>/summary.json`.

## Links

QCC-19, QCC-63, [S5](2026-11-19-dqi-condition-statistics.md), [explorer](2026-11-25-explorer-dqi-dfthcsos.md), [cheap cuts](2026-11-28-best-cheap-cuts-negative.md).
