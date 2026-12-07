---
id: 2026-12-07-invsqrt-pebbling-37q
date: 2026-12-07
title: "Pebbling and width on the 37-qubit bb676b95 in best/: 0 of 451 repeats holdable, 340 peak segments"
type: experiment
benchmark: invsqrt
methods: [pebbling, rematerialisation, width-profile]
status: done
outcome: negative
commit: HEAD
prs: []
experiments: []
rows: [bb676b95]
studies: []
backfilled: false
licence_touched: true
---

## Question

The 2026-11-24 pebbling bound was measured on our 43-qubit line, not on the 37-qubit public circuit `bb676b95` that is in `best/invsqrt`. Does the closed verdict carry over?

## Setup

`best/invsqrt/invsqrt.kmb` converted to text (1,553 Toffoli-like, 10 T-like, 37 qubits). `src/invsqrt_gen/port/repeats.py` and `width.py`, 2,048 samples, seed 1, unchanged.

## Results

### Quantitative

- 1,470 CCX; 451 consecutive repeated products; **0 holdable** below the peak of 37 [M].
- Width profile: 37 live for 17,159 of 56,247 steps (30.5%) in 340 segments; 36 or more for 55.3%; the minimum is 29 [M].

### Qualitative

Same picture as the 43-qubit line: repeats are compute/uncompute copies separated by a peak stretch. Dropping to 36 qubits (+2.27%) would need all 340 peak segments removed, a redesign and not a scheduling change.

## Decision

invsqrt pebbling and width levers are closed on the circuit actually in `best/` too. Only a new public circuit changes this.

## Reproduce

`uv run python src/invsqrt_gen/port/repeats.py bb676b95.kmx --samples 2048 --seed 1` and `width.py` likewise, after `Circuit.from_file(...).to_file(...)`.

## Links

QCC-61, [43-qubit pebbling](2026-11-24-invsqrt-pebbling-bound.md).
