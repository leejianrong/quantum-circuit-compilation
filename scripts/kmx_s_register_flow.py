"""Register-level dataflow of Toffoli-class gates on the syndrome registers S0..S69 (QCC-63).

Usage: kmx_s_register_flow.py TEXT OUT.json [BUCKET_T] [MAX_T]. A wire maps to its S register through the
leading REGISTER/APPEND_TO_REGISTER block; other wires map to "A" (ancilla). Each CCX is classified by
(control register, control register, target register); runs of the same unordered control pair and
target register are the multiplier-sized blocks (a schoolbook GF(2^12) product is 144 Toffolis).
Per bucket: gates, distinct triples, how many gates have target register equal to a control register
(in-place update) and how many have both controls in the same register, plus the run-length histogram.
"""

import collections
import json
import sys


def main() -> None:
    bucket = int(sys.argv[3]) if len(sys.argv) > 3 else 10000
    max_t = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9
    reg_of: dict[str, str] = {}
    pend: dict[str, list[str]] = {}
    names: dict[str, str] = {}
    t = 0
    rows: list[dict] = []
    triples: collections.Counter = collections.Counter()
    runs: collections.Counter = collections.Counter()
    run_key = None
    run_len = 0
    stats = collections.Counter()

    def reg(w: str) -> str:
        return reg_of.get(w, "A")

    def flush(i: int) -> None:
        rows.append(
            {
                "t0": i * bucket,
                "gates": stats["n"],
                "triples": len(triples),
                "inplace": stats["inplace"],
                "same_pair": stats["same_pair"],
                "anc_ctl": stats["anc_ctl"],
                "top": [[list(k), c] for k, c in triples.most_common(6)],
            }
        )

    i = 0
    with open(sys.argv[1]) as f:
        for ln in f:
            p = ln.split()
            op = p[0]
            if op == "APPEND_TO_REGISTER":
                if p[1][0] == "q":
                    pend.setdefault(p[2], []).append(p[1])
                continue
            if op == "REGISTER":
                nm = p[2].strip('"')
                if nm.startswith("S"):
                    names[p[1]] = nm
                    for w in pend.get(p[1], []):
                        reg_of[w] = nm
                continue
            if op != "CCX":
                if op in ("CCZ", "CSWAP"):
                    t += 1
                    if t % bucket == 0:
                        flush(i)
                        i += 1
                        triples.clear()
                        stats.clear()
                continue
            if len(p) >= 3 and p[-2] == "if":
                p = p[:-2]
            c1, c2, tg = reg(p[1]), reg(p[2]), reg(p[3])
            key = (tuple(sorted((c1, c2))), tg)
            triples[key] += 1
            stats["n"] += 1
            if tg != "A" and tg in (c1, c2):
                stats["inplace"] += 1
            if c1 == c2 and c1 != "A":
                stats["same_pair"] += 1
            if c1 == "A" or c2 == "A":
                stats["anc_ctl"] += 1
            if key == run_key:
                run_len += 1
            else:
                if run_key is not None and t < max_t:
                    runs[min(run_len, 400)] += 1
                run_key, run_len = key, 1
            t += 1
            if t % bucket == 0:
                flush(i)
                i += 1
                triples.clear()
                stats.clear()
            if t >= max_t:
                break
    if stats["n"]:
        flush(i)
    out = {"T": t, "registers": len(set(reg_of.values())), "rows": rows, "runs": sorted(runs.items())}
    json.dump(out, open(sys.argv[2], "w"))
    print(f"T={t} S registers={out['registers']} S wires={len(reg_of)}")
    print("   bucket(T)  ccx triples inplace same_pair anc_ctl")
    for r in rows:
        print(
            f"{r['t0']:>12} {r['gates']:>5} {r['triples']:>7} {r['inplace']:>7} "
            f"{r['same_pair']:>9} {r['anc_ctl']:>7}"
        )
    big = [(k, v) for k, v in out["runs"] if v >= 1]
    print("run length -> count (top 15 by count):", sorted(big, key=lambda x: -x[1])[:15])


if __name__ == "__main__":
    main()
