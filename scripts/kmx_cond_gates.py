"""Classically conditioned gates per phase, and what the conditioned CX act on (QCC-63).

Usage: kmx_cond_gates.py TEXT OUT.json [BUCKET_T] [CX_MAX_T]. A gate is conditioned when it has an inline
`if bN` or sits inside PUSH_CONDITION ... POP_CONDITION. Per bucket of Toffoli-class gates: conditioned
and unconditioned counts of every op. For the first CX_MAX_T Toffolis also: conditioned CX by
(control, target) class (S = one of the 840 syndrome wires, A = other), distinct targets, controls and
pairs, and the largest repeat count of one pair. A conditioned linear stage shows as many conditioned CX
on few distinct pairs.
"""

import collections
import json
import sys


def main() -> None:
    bucket = int(sys.argv[3]) if len(sys.argv) > 3 else 40000
    cx_max = int(sys.argv[4]) if len(sys.argv) > 4 else 40000
    s_wires: set[str] = set()
    rows: dict[int, collections.Counter] = collections.defaultdict(collections.Counter)
    tot: collections.Counter = collections.Counter()
    cls: collections.Counter = collections.Counter()
    pairs: collections.Counter = collections.Counter()
    t = 0
    stack = 0
    with open(sys.argv[1]) as f:
        for ln in f:
            p = ln.split()
            op = p[0]
            if op == "APPEND_TO_REGISTER":
                if p[1][0] == "q":
                    s_wires.add(p[1])
                continue
            if op == "REGISTER":
                continue
            if op == "PUSH_CONDITION":
                stack += 1
                continue
            if op == "POP_CONDITION":
                stack -= 1
                continue
            inline = len(p) >= 3 and p[-2] == "if"
            if inline:
                p = p[:-2]
            cond = inline or stack > 0
            key = ("c_" if cond else "") + op
            rows[t // bucket][key] += 1
            tot[key] += 1
            if cond and op == "CX" and t < cx_max:
                cls[("S" if p[1] in s_wires else "A") + ">" + ("S" if p[2] in s_wires else "A")] += 1
                pairs[(p[1], p[2])] += 1
            if op in ("CCX", "CCZ", "CSWAP"):
                t += 1
    ops = ["c_BIT_INVERT", "c_BIT_STORE0", "c_CX", "c_SWAP", "c_CZ", "c_Z", "c_CCX", "CX"]
    out = {
        "T": t,
        "totals": dict(tot),
        "rows": {str(b * bucket): dict(c) for b, c in sorted(rows.items())},
        "cx_classes": dict(cls),
        "cx_targets": len({b for _, b in pairs}),
        "cx_controls": len({a for a, _ in pairs}),
        "cx_pairs": len(pairs),
        "cx_max_repeat": max(pairs.values(), default=0),
    }
    json.dump(out, open(sys.argv[2], "w"))
    print(f"T={t}")
    print(f"{'T0':>8} " + " ".join(f"{k:>12}" for k in ops))
    for b in sorted(rows):
        print(f"{b * bucket:>8} " + " ".join(f"{rows[b][k]:>12}" for k in ops))
    print(f"{'total':>8} " + " ".join(f"{tot[k]:>12}" for k in ops))
    print(f"conditioned CX in first {cx_max} T by control>target class: {dict(cls)}")
    print(
        f"distinct targets {out['cx_targets']}, controls {out['cx_controls']}, pairs {out['cx_pairs']}, "
        f"max repeats of one pair {out['cx_max_repeat']}"
    )


if __name__ == "__main__":
    main()
