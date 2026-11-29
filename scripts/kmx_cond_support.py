"""Toffoli-class gates under E-derived conditions: how many E registers does the condition use? (QCC-63)

Usage: kmx_cond_support.py TEXT OUT.json. Registers are 12 bits (E_j = bits 12j to 12j+11). The support
of a classical bit is the set of E registers it depends on, propagated through BIT_INVERT, BIT_STORE
and conditions.
"""

import collections
import json
import sys

E_LIMIT = 49140
supp: dict[str, int] = collections.defaultdict(int)
written: set[str] = set()


def sup(bit: str) -> int:
    n = int(bit[1:])
    if n < E_LIMIT and bit not in written:
        return 1 << (n // 12)
    return supp[bit]


stack: list[int] = []
hist: collections.Counter = collections.Counter()  # (op, registers in support) -> gates
distinct: dict[int, set] = collections.defaultdict(set)
with open(sys.argv[1]) as f:
    for ln in f:
        p = ln.split()
        op = p[0]
        if op in ("REGISTER", "APPEND_TO_REGISTER"):
            continue
        if op == "PUSH_CONDITION":
            stack.append(sup(p[2]))
            continue
        if op == "POP_CONDITION":
            stack.pop()
            continue
        inline = 0
        if len(p) >= 3 and p[-2] == "if":
            inline = sup(p[-1])
            p = p[:-2]
        cs = inline
        for m in stack:
            cs |= m
        if op in ("BIT_STORE0", "BIT_STORE1", "BIT_INVERT"):
            t = p[1]
            keep = sup(t) if (op == "BIT_INVERT" or cs) else 0
            supp[t] = keep | cs
            written.add(t)
        elif op == "HMR":
            supp[p[2]] = cs
            written.add(p[2])
        elif op in ("CCX", "CCZ", "CSWAP") and cs:
            k = bin(cs).count("1")
            hist[(op, k)] += 1
out = sorted(((op, k, c) for (op, k), c in hist.items()), key=lambda x: (x[0], x[1]))
json.dump(out, open(sys.argv[2], "w"))
by = collections.Counter()
for _op, k, c in out:
    by[min(k, 8)] += c
print("Toffoli-class gates under an E-dependent condition, by E registers in support (8 = 8+):")
print(dict(sorted(by.items())))
