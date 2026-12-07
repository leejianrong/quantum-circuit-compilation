"""Role breakdown of the Toffolis in a dfthcsos angle_k loader text (QCC-16, QCC-73).

Usage: kmx_angle_roles.py TEXT [SEL] [WORD]. Qubits q0..SEL-1 are the selection register, the next WORD
are the word registers, the rest are ancillas (the builder allocates them last). Prints CCX counts per
(control class pair, target class), HMR targets per class, and CZ/CX counts per class pair.
"""

import sys
from collections import Counter


def main() -> None:
    sel = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    word = int(sys.argv[3]) if len(sys.argv) > 3 else 35

    def cls(q: str) -> str:
        i = int(q[1:])
        return "S" if i < sel else "W" if i < sel + word else "A"

    cc: Counter[str] = Counter()
    hm: Counter[str] = Counter()
    cz: Counter[str] = Counter()
    cx: Counter[str] = Counter()
    zc: Counter[str] = Counter()
    tgt_seen: set[str] = set()
    ccx_fresh = 0
    for ln in open(sys.argv[1]):
        p = ln.split()
        op = p[0]
        if len(p) >= 3 and p[-2] == "if":
            p = p[:-2]
        if op == "CCX":
            a, b, t = p[1:4]
            key = "".join(sorted(cls(a) + cls(b))) + ">" + cls(t)
            cc[key] += 1
            if t not in tgt_seen and cls(t) == "A":
                ccx_fresh += 1
            tgt_seen.add(t)
        elif op == "HMR":
            hm[cls(p[1])] += 1
        elif op == "CZ":
            cz["".join(sorted(cls(p[1]) + cls(p[2])))] += 1
        elif op == "CX":
            cx[cls(p[1]) + ">" + cls(p[2])] += 1
        elif op == "Z":
            zc[cls(p[1])] += 1
    print("CCX", dict(cc), "first-use ancilla targets", ccx_fresh)
    print("HMR", dict(hm))
    print("CZ", dict(cz))
    print("CX", dict(cx))
    print("Z", dict(zc))


if __name__ == "__main__":
    main()
