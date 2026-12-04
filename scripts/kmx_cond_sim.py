"""Simulate the classical bit network with random E and list the conditioned quantum gates that fire (QCC-63).

Usage: kmx_cond_sim.py TEXT OUT.json SEED [MAX_T]. Bits below 49140 are the input E bits (random, from
SEED); HMR results are random too. BIT_INVERT flips a bit, BIT_STORE0/1 set it, and each applies only
when its inline `if bN` and every PUSH_CONDITION on the stack hold. Records, up to MAX_T Toffoli-class
gates, every conditioned CX, SWAP, CZ and Z that fires as [control or a, target or b, T index, op] in
execution order, so the firing network can be compared between seeds and composed into a linear map
on the syndrome wires.
"""

import json
import random
import sys

E_LIMIT = 49140


def main() -> None:
    seed = int(sys.argv[3])
    max_t = int(sys.argv[4]) if len(sys.argv) > 4 else 60000
    rng = random.Random(seed)
    bits: dict[str, int] = {}

    def val(b: str) -> int:
        v = bits.get(b)
        if v is None:
            v = rng.getrandbits(1) if int(b[1:]) < E_LIMIT else 0
            bits[b] = v
        return v

    stack: list[int] = []  # truth value of each open condition
    off = 0  # number of open conditions that are false
    t = 0
    fired: list[list] = []
    seen_cond = 0
    with open(sys.argv[1]) as f:
        for ln in f:
            p = ln.split()
            op = p[0]
            if op == "PUSH_CONDITION":
                v = val(p[2])
                stack.append(v)
                off += 1 - v
                continue
            if op == "POP_CONDITION":
                off -= 1 - stack.pop()
                continue
            if op in ("REGISTER", "APPEND_TO_REGISTER"):
                continue
            if len(p) >= 3 and p[-2] == "if":
                live = off == 0 and val(p[-1]) == 1
                inline = True
                p = p[:-2]
            else:
                live = off == 0
                inline = False
            if op == "BIT_INVERT":
                if live:
                    bits[p[1]] = val(p[1]) ^ 1
            elif op == "BIT_STORE0":
                if live:
                    bits[p[1]] = 0
            elif op == "BIT_STORE1":
                if live:
                    bits[p[1]] = 1
            elif op == "HMR":
                if live:
                    bits[p[2]] = rng.getrandbits(1)
            elif op in ("CX", "SWAP", "CZ"):
                if (inline or stack) and live:
                    fired.append([p[1], p[2], t, op])
                    seen_cond += 1
            elif op == "Z":
                if (inline or stack) and live:
                    fired.append([p[1], "", t, op])
                    seen_cond += 1
            elif op in ("CCX", "CCZ", "CSWAP"):
                t += 1
                if t >= max_t:
                    break
    json.dump({"seed": seed, "T": t, "fired": fired}, open(sys.argv[2], "w"))
    print(f"seed {seed}: T={t}, conditioned gates fired={len(fired)}")


if __name__ == "__main__":
    main()
