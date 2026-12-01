---
id: 2026-11-29-dqi-public-works-in-place-on-s
date: 2026-11-29
title: "DQI: the public 141f02ac applies 90% or more of its Toffolis directly to the 840 syndrome wires from the first gate; fixed4 reads them as controls into a 33-wire workspace for its first 70k T"
type: experiment
benchmark: dqi
methods: [working-set, toffoli-roles]
status: done
outcome: positive
commit: fc95660
prs: []
experiments: []
rows: [141f02ac, 599cb515]
studies: [docs/experiments/dqi-70x-study.md]
corrects: []
backfilled: false
licence_touched: true
---

## Question

Step 1 and 2 of the plan in [the forward/return split](2026-11-29-dqi-public-has-no-narrow-extractor.md): does any public text describe the algorithm of `141f02ac`, and what stage structure shows in its working sets and in the wires its Toffolis act on? Static analysis only; nothing was built or verified.

## Setup

Text read: the credit and notice files under `public/` (yoyobar `UPSTREAM-ALEX-V116/V117/V118/V123-NOTICES.md`, isabe11am00re and kirilltym credit files, the 25-218 notebook). Scripts, run on the text of `best/dqi/dqi.kmb` and of `fixed4.kmb`: `scripts/kmx_lifetimes.py` (distinct Toffoli-touched wires per 10,000 Toffolis, wires used for the first and last time, overlap with the previous window) and `scripts/kmx_toffoli_roles.py` (per 10,000 Toffolis: how many have a syndrome wire as target, as control only, or no syndrome wire). Syndrome wires are the 840 qubits of the leading `APPEND_TO_REGISTER` block. The qubit ids of the public file are scrambled (`S0` is `q214, q150, q50, ...`), so block structure cannot be read from ids.

## Results

### Quantitative

Step 1: no public text describes the algorithm. The notices and credits only name the lineage: the 25-218 notebook credits the 900-qubit decoder `4b572141` to tonylica, building on syed3000, ThemBones, Atakan Aldemir, SomeJoint and James Day; yoyobar's v70 notice says SomeJoint's 900-qubit decoder has "a narrow return for the undo of extraction" [M]. No generator source for this line is in `public/`. The notebook names `4b572141` while our `best/dqi` file is `141f02ac`; I have not checked that they are one circuit, so the lineage is [I] for our file.

Step 2, Toffoli-class gates with a syndrome wire as target, per 10,000 Toffolis [M]:

| window (T) | public: target in S | public: S only as control | fixed4: target in S | fixed4: S only as control |
|---|---:|---:|---:|---:|
| 0 to 10k | 8,960 | 931 | 24 | 8,386 |
| 20k to 40k | 9,185 to 9,407 | 593 to 815 | 96 | 9,304 |
| 60k to 70k | 9,918 | 82 | 72 | 9,478 |
| 70k to 80k | 9,857 | 143 | 5,199 | 4,628 |
| scan | 909 | 8,801 to 8,811 | 909 | 9,091 |
| 170k to 190k | 8,863 to 9,724 | 275 to 1,097 | 909 (scan) | 9,091 |

Working sets: the public circuit touches 869 wires with Toffolis in its first 10,000; `fixed4` touches 212 and reaches 300 only after 40k, and does not exceed 370 before T=100k. The scan is the same in both circuits: exactly 426 wires at overlap 1.0 for three consecutive windows, at T 140k to 170k (public) and 170k to 200k (`fixed4`), with 909 target-in-S Toffolis per 10,000 in both [M]. Outside the scan the public circuit has an S target for 75% to 99% of its Toffolis in all but five windows: T 40k, 50k, 120k (27%, 47%, 59%) and 250k, 260k (23%), where S is mostly a control into other wires.

### Qualitative

The public circuit does its E-independent arithmetic in place on the syndrome registers: the 840 syndrome wires plus about 60 ancillas are both the input and the working memory, and the forward pass transforms them from the first gate. Our `fixed4` is the D70 design: it copies out through a 33-target extractor (S as controls only; 156.7k T over forward and return), then synthesises and runs the outer in a separate workspace. Both spend the same on the scan, so the structure above and below it is what differs. This is a hint at the public stage design, not a derivation of it: it says what the wires do, not which arithmetic they compute.

## Decision

1. Do not try to patch `fixed4`: the extractor is the thing the public design does not have.
2. A stage design needs the arithmetic, not only the wiring. Next, from the public circuit alone: segment the in-place phases by the dependence of S-targeted Toffolis (which register pairs feed which target register, from the scrambled ids via the `REGISTER` blocks) to see whether the first 40k T is a per-register map, a pairwise product or a full linear solve. Then test whether `src/dqi_gen/cayley.py`, `bezout.py` or `thiele.py` give an in-place pass of that shape.
3. No Kaggle run until a stage design exists; no promotion or submission affected.

## Reproduce

`python scripts/kmx_lifetimes.py TEXT out.json 10000` and `python scripts/kmx_toffoli_roles.py TEXT out.json 10000` on the text of `best/dqi/dqi.kmb` and `fixed4.kmb` (each about 2 minutes on the 1.3 GB text).

## Links

QCC-19, QCC-63, [forward/return split](2026-11-29-dqi-public-has-no-narrow-extractor.md).
