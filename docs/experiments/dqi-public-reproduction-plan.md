# DQI: what it would take to reproduce, then beat, the public 141f02ac (QCC-63, parked 2026-12-07)

DQI is parked by owner decision on 2026-12-07 after eight static and simulation studies of the public circuit. This note
records what we know, what we do not, and the work packages that would be needed, so it can be picked up without redoing
the analysis. Tags: [M] measured by us, [I] inferred, [V] read from a source.

## Target and the one fact that decides the value

| | T (static Toffoli-class) | qubits | worst-salt ratio |
|---|---:|---:|---:|
| public `141f02ac` (in `best/dqi`) | 318,971 | 900 | 79.44 |
| our `fixed4` `599cb515` | 384,762 | 889 | 67.30 |

`best/dqi` already holds the public circuit, so **reproducing it changes the hosted score by nothing**. Value comes only from a
circuit that beats 79.44: DQI ratio x r moves the geometric mean by r^(1/3) (a 1.05x DQI gain is 1.6%). The work below is
worth doing only if the optimiser (work package 3) can find fewer product terms than the public circuit uses.

## What is known

All from `scripts/kmx_*.py` run on the text of `best/dqi/dqi.kmb` and `fixed4.kmb` (a 1.3 GB text each, from
`bench`/`kickmix` `Circuit.to_file`; ours live in `~/qcc-work/`).

1. The gap is 65.8k T. Our E-conditioned scan costs the same (45,045 against 44,275 T, the same 426 wires) and the public
   circuit's classical front end is not the gap; the 64k is in unconditioned arithmetic, spread over forward (-33.0k) and
   return (-32.0k) [M] ([E phase](../log/entries/2026-11-29-dqi-e-phase-not-the-gap.md),
   [forward/return split](../log/entries/2026-11-29-dqi-public-has-no-narrow-extractor.md)).
2. The public circuit works in place on the 840 syndrome wires: 75% to 99% of its Toffolis outside the scan target one. Ours
   copies out through a 33-wire extractor (156.7k T) first [M] ([in place](../log/entries/2026-11-29-dqi-public-works-in-place-on-s.md)).
3. Our Toffolis come in register-level kernels (runs of 42 and 99 per register triple: 290.7k CCX, 80% of ours). The public
   circuit has 70% single-gate runs and thousands of distinct register triples per window, with the same count of 9-gate blocks
   (about 37k CCX) [M] ([run lengths](../log/entries/2026-12-03-dqi-kernel-run-lengths.md)).
4. The public front end builds an E-dependent quadratic phase by CX conjugation: 11 large conditioned CX blocks per seed, each the
   identity on the syndrome wires, around single CZ gates; free in T [M]
   ([phase synthesis](../log/entries/2026-12-04-dqi-conditioned-blocks-are-phase-synthesis.md), which corrects
   [the multiplication reading](../log/entries/2026-12-04-dqi-classical-controlled-linear-stage.md)).
5. The first Toffoli is preceded by 8,016 CX (a global linear mixing of the syndrome); the first 40 Toffolis multiply two wires
   that each hold a linear form of the syndrome and XOR the product into one of about seven accumulator ancillas, with 650 to 850
   CX between pairs of forms. The accumulators have degree 2 until about T=50 and degree 10 to 12 by T=100 to 500; 40 syndrome
   wires and 48 ancillas depend on 66 to 68 of the 70 registers by T=200 [M]
   ([degree probe](../log/entries/2026-12-07-dqi-public-early-structure-degree-probe.md)).

## What is not known

The decoder step the early products belong to, the field basis the wires were mixed into, how many rank-1 terms the public
circuit spends per field product (our kernels use 42, 99 and 144), the algorithm of the return pass, and whether the 70%
single-gate runs are one decomposition applied everywhere or several. No public text describes it (the notices only credit the
lineage: tonylica, SomeJoint, syed3000, ThemBones and others) and no generator source for this line is in `public/`.

## Work packages

**1. Read the terms (static, days 1 to 2).** For the first N Toffolis (while controls are still pure linear forms of the input
bits, true for roughly the first 50), record each Toffoli as (u, v, target) with u, v the GF(2) forms on the 840 syndrome bits,
by simulating CX, SWAP and X on forms (the `kmx_degree_probe.py` loop with forms instead of lanes). Sum the terms per accumulator
into a quadratic form and compute its rank and its polarisation matrix. Output: terms per accumulator against rank. **Kill
criterion:** if terms per product equal our kernel sizes (42, 99, 144) the public saving is not rank and the plan stops.

**2. Name the map (days 2 to 4).** Recover the linear isomorphism between the wire basis and the polynomial basis (try
x^12+x^6+x^4+x+1 first) by matching the recovered forms against `src/dqi_gen` field multiplication, squaring and Itoh-Tsujii
chains; test the candidates offline on random inputs. Output: which syndrome products and powers the first stage computes.

**3. Optimiser (the new tool, weeks).** Input: a bilinear or quadratic target map over GF(2) (a field product, a sum of products,
or the whole first stage). Output: rank-1 terms (u_i, v_i, w_i) minimising the count r with sum w_i (u_i.x)(v_i.y) equal to the
map, then a schedule: controls realised by a CX network over the in-place wires, ordered to keep the CX count low (free in T but
bounded by gate count and verifier time), products fanned out to the targets by CX. Methods in order: known constructions for
GF(2^12) products (Karatsuba and CRT or interpolation constructions, published rank upper bounds around 3n), then a local search
over decompositions (flip-graph style moves on the terms, or SAT for small cases). Cost model: T = r per product, Q unchanged at
about 900 because controls are formed in place. Unit tests: every candidate decomposition is checked against exhaustive or random
evaluation of the target map.

**4. Return and fixups (weeks).** The public return costs 147.8k T with 5 to 10 times our Z and CZ density per Toffoli (HMR plus
fixups). Needs a design for uncomputing the in-place state with measurement-based corrections; start from `src/dqi_gen/stages.py`
and the stage ledger in `analysis/numbers/dqi.json`.

**5. Integration and verification.** Build in `src/dqi_gen`, check functional equality on the small instances
(`dqi-small-instances.md`), then Kaggle only (`bench kaggle run notebooks/dqi_gen`, `notebooks/dqi_verify`), 10 salts, never
locally (ADR-0002). Promote only after a verified win over `best/dqi`; never submit without the owner.

## Cost and risk

Packages 1 and 2 are cheap and decide whether to continue. Package 3 is a research tool with uncertain payoff, and 4 is a stage
redesign; together they are weeks. The measured rates: a DQI qubit is 0.23% of the score and one qubit is about 830 Toffolis, so
saving 1,000 T is worth about 0.3%.

## Tools already in the repository

`scripts/kmx_constprop.py`, `kmx_cancel_pairs.py`, `kmx_cond_taint.py`, `kmx_cond_support.py`, `kmx_phase_split.py`,
`kmx_lifetimes.py`, `kmx_toffoli_roles.py`, `kmx_s_register_flow.py`, `kmx_cond_gates.py`, `kmx_cond_sim.py` and
`kmx_degree_probe.py` (modes degree and support); `bench index` and `bench view` for the explorer pages.
