"""Algebraic degree of every wire as a function of the syndrome inputs, at checkpoints (QCC-63).

Usage: kmx_degree_probe.py TEXT OUT.json SEED T1,T2,... [support] Runs the circuit as a classical bit-parallel
simulation (permutation gates only; phases ignored; R and HMR reset the wire, HMR results are random;
conditioned gates use the classical bit network with one fixed random E). 8,192 lanes hold 2 groups, each
a random base point x and 12 random directions with all 4,096 corners x + sum of a subset of directions;
the syndrome wires are random and every other wire 0. At each checkpoint (a Toffoli count) the degree of
each wire in the syndrome inputs is the largest j with a nonzero j-th derivative (a lower bound that is
tight with high probability, capped at K=12). Reported as a histogram, separately for syndrome wires and
others, with the number of syndrome wires still equal to their input. With `support` the histogram is
instead the number of syndrome registers each wire depends on (70 groups of 16 lanes: the base point with
the 12 bits of one register randomised).
"""

import json
import random
import sys

E_LIMIT = 49140
G = 2
K = 12
L = G * (1 << K)
ALL = (1 << L) - 1
# MJ[j]: lanes whose low j corner bits are zero (the base corner of each j-cube)
MJ = [0] * (K + 1)
for lane in range(L):
    for j in range(K + 1):
        if lane & ((1 << j) - 1) == 0:
            MJ[j] |= 1 << lane


def degree(v: int) -> int:
    """Largest j with a nonzero j-th derivative (j directions, 2^j lanes); 0 for a constant."""
    if v == 0 or v == ALL:
        return 0
    folds = [v]
    for i in range(K):
        v ^= v >> (1 << i)
        folds.append(v)
    for j in range(K, 0, -1):
        if folds[j] & MJ[j]:
            return j
    return 0


def main() -> None:
    seed = int(sys.argv[3])
    support = len(sys.argv) > 5 and sys.argv[5] == "support"
    global L, ALL
    if support:
        L = 70 * 16
        ALL = (1 << L) - 1
    checks = sorted(int(x) for x in sys.argv[4].split(","))
    rng = random.Random(seed)
    pend: dict[str, list[str]] = {}
    swires: list[str] = []
    q: dict[str, int] = {}
    init: dict[str, int] = {}
    bits: dict[str, int] = {}
    out: dict[int, dict] = {}
    stack: list[int] = [ALL]
    t = 0
    started = False

    def val(b: str) -> int:
        v = bits.get(b)
        if v is None:
            v = (ALL if rng.getrandbits(1) else 0) if int(b[1:]) < E_LIMIT else 0
            bits[b] = v
        return v

    def deps(v: int) -> int:
        """Number of syndrome registers the wire depends on (support mode)."""
        n = 0
        for r in range(70):
            grp = (v >> (r * 16)) & 0xFFFF
            if grp != 0 and grp != 0xFFFF:
                n += 1
        return n

    def snapshot() -> None:
        res: dict = {"S": {}, "other": {}, "S_unchanged": 0}
        for w, v in q.items():
            grp = "S" if w in init else "other"
            dg = str(degree(v)) if not support else str(deps(v))
            res[grp][dg] = res[grp].get(dg, 0) + 1
            if grp == "S" and v == init[w]:
                res["S_unchanged"] += 1
        out[t] = res
        print(
            t, {k: dict(sorted(v.items())) if isinstance(v, dict) else v for k, v in res.items()}, flush=True
        )

    with open(sys.argv[1]) as f:
        for ln in f:
            p = ln.split()
            op = p[0]
            if op == "APPEND_TO_REGISTER":
                if p[1][0] == "q":
                    pend.setdefault(p[2], []).append(p[1])
                continue
            if op == "REGISTER":
                if p[2].strip('"').startswith("S"):
                    swires.extend(pend.get(p[1], []))
                continue
            if not started and support:
                started = True
                xb = [rng.getrandbits(1) for _ in swires]
                for i, w in enumerate(swires):
                    v = 0
                    for r in range(70):
                        for k in range(16):
                            bit = xb[i] if (i // 12 != r or k == 0) else rng.getrandbits(1)
                            v |= bit << (r * 16 + k)
                    q[w] = v
                    init[w] = v
            if not started:
                started = True
                dirs = [[[rng.getrandbits(1) for _ in range(K)] for _ in range(G)] for _ in swires]
                base = [[rng.getrandbits(1) for _ in range(G)] for _ in swires]
                for i, w in enumerate(swires):
                    v = 0
                    for g in range(G):
                        d = dirs[i][g]
                        for c in range(1 << K):
                            bit = base[i][g]
                            for k in range(K):
                                if c >> k & 1:
                                    bit ^= d[k]
                            v |= bit << (g * (1 << K) + c)
                    q[w] = v
                    init[w] = v
            if op == "PUSH_CONDITION":
                stack.append(stack[-1] & val(p[2]))
                continue
            if op == "POP_CONDITION":
                stack.pop()
                continue
            m = stack[-1]
            if len(p) >= 3 and p[-2] == "if":
                m &= val(p[-1])
                p = p[:-2]
            g = q.get
            if op == "CX":
                q[p[2]] = g(p[2], 0) ^ (g(p[1], 0) & m)
            elif op == "CCX":
                q[p[3]] = g(p[3], 0) ^ (g(p[1], 0) & g(p[2], 0) & m)
                t += 1
                if t in checks:
                    snapshot()
                    if t == checks[-1]:
                        break
            elif op == "BIT_INVERT":
                bits[p[1]] = val(p[1]) ^ m
            elif op == "BIT_STORE0":
                bits[p[1]] = val(p[1]) & ~m & ALL
            elif op == "BIT_STORE1":
                bits[p[1]] = val(p[1]) | m
            elif op == "SWAP":
                a, b = g(p[1], 0), g(p[2], 0)
                d = (a ^ b) & m
                q[p[1]], q[p[2]] = a ^ d, b ^ d
            elif op == "X":
                q[p[1]] = g(p[1], 0) ^ m
            elif op == "CSWAP":
                c, a, b = g(p[1], 0) & m, g(p[2], 0), g(p[3], 0)
                d = (a ^ b) & c
                q[p[2]], q[p[3]] = a ^ d, b ^ d
                t += 1
                if t in checks:
                    snapshot()
            elif op == "CCZ":
                t += 1
                if t in checks:
                    snapshot()
            elif op == "R":
                q[p[1]] = g(p[1], 0) & ~m & ALL
            elif op == "HMR":
                q[p[1]] = g(p[1], 0) & ~m & ALL
                bits[p[2]] = (val(p[2]) & ~m) | (rng.getrandbits(L) & m)
    json.dump({"seed": seed, "snapshots": {str(k): v for k, v in out.items()}}, open(sys.argv[2], "w"))


if __name__ == "__main__":
    main()
