"""Toffoli working sets along the Toffoli index of a kickmix text circuit (QCC-63).

Usage: kmx_lifetimes.py TEXT OUT.json [BUCKET_T]. Only Toffoli-class gates (CCX, CCZ, CSWAP) count as a
touch: every wire is initialised at the start and measured at the end, so any-touch lifetimes are flat.
Per bucket of Toffolis: qubits used for the first time, qubits used for the last time, distinct qubits
used, and the overlap (Jaccard) of the used set with the previous bucket, which drops at stage
boundaries.
"""

import json
import sys

TOFF = ("CCX", "CCZ", "CSWAP")
SKIP = ("REGISTER", "PUSH_CONDITION", "POP_CONDITION", "BIT_STORE0", "BIT_STORE1")


def main() -> None:
    bucket = int(sys.argv[3]) if len(sys.argv) > 3 else 10000
    first: dict[str, int] = {}
    last: dict[str, int] = {}
    inputs: set[str] = set()
    t = 0
    used: dict[int, set] = {}
    with open(sys.argv[1]) as f:
        for ln in f:
            p = ln.split()
            op = p[0]
            if op == "APPEND_TO_REGISTER":
                inputs.update(x for x in p[2:] if x[0] == "q")
                continue
            if op in SKIP:
                continue
            if len(p) >= 3 and p[-2] == "if":
                p = p[:-2]
            if op not in TOFF:
                continue
            t += 1
            b = (t - 1) // bucket
            for x in p[1:]:
                if x[0] == "q":
                    if x not in first:
                        first[x] = t - 1
                    last[x] = t - 1
                    used.setdefault(b, set()).add(x)
    n_b = (t - 1) // bucket + 1
    born = [0] * n_b
    died = [0] * n_b
    for q, a in first.items():
        born[a // bucket] += 1
        died[last[q] // bucket] += 1
    rows = []
    prev: set = set()
    for i in range(n_b):
        u = used.get(i, set())
        jac = len(u & prev) / max(len(u | prev), 1)
        rows.append(
            {"t0": i * bucket, "used": len(u), "first": born[i], "last": died[i], "jaccard": round(jac, 3)}
        )
        prev = u
    json.dump({"T": t, "qubits": len(first), "bucket": bucket, "rows": rows}, open(sys.argv[2], "w"))
    print(f"T={t} qubits used by a Toffoli={len(first)}")
    print("   bucket(T)  used first  last jaccard")
    for r in rows:
        print(f"{r['t0']:>12} {r['used']:>5} {r['first']:>5} {r['last']:>5} {r['jaccard']:>7}")


if __name__ == "__main__":
    main()
