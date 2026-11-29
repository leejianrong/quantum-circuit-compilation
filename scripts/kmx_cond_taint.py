"""Which gates run under conditions that depend on the input E bits, measurement results, or both? (QCC-63)

Usage: kmx_cond_taint.py TEXT OUT.json   (TEXT from `kickmix.Circuit.to_file`)

Every classical bit carries a dependency mask: 1 = input E bit (id < 49140, never written), 2 = HMR
result, 4 = computed from E bits by classical BIT ops (a "derived" bit), 0 = constant. BIT_INVERT and
BIT_STORE copy or clear masks, and a condition adds its mask to what it controls. For each quantum gate
the mask of its enclosing condition stack (plus an inline `if`) is recorded, with counts per opcode, and
for Z and CZ the qubits touched.
"""

import collections
import json
import sys

E_LIMIT = 49140
dep = collections.defaultdict(int)  # bit -> mask (default constant 0 once written; inputs set below)
written = set()


def mask_of(bit: str) -> int:
    n = int(bit[1:])
    if n < E_LIMIT and bit not in written:
        return 1
    return dep[bit]


stack: list[int] = []
counts: dict[str, collections.Counter] = {}
qhist: dict[str, collections.Counter] = {"Z": collections.Counter(), "CZ": collections.Counter()}
per_phase: dict[str, collections.Counter] = {}
first_gate = None
n = 0
with open(sys.argv[1]) as f:
    for ln in f:
        n += 1
        p = ln.split()
        op = p[0]
        if op in ("REGISTER", "APPEND_TO_REGISTER"):
            continue
        if op == "PUSH_CONDITION":
            stack.append(mask_of(p[2]))
            continue
        if op == "POP_CONDITION":
            stack.pop()
            continue
        inline = 0
        if len(p) >= 3 and p[-2] == "if":
            inline = mask_of(p[-1])
            p = p[:-2]
        cm = inline
        for m in stack:
            cm |= m
        if op in ("BIT_STORE0", "BIT_STORE1", "BIT_INVERT"):
            t = p[1]
            if op == "BIT_INVERT":
                dep[t] = mask_of(t) | cm
            else:
                # a store under a condition keeps the old value on the other branch
                dep[t] = (mask_of(t) if cm else 0) | cm
            if dep[t] & 1:
                dep[t] |= 4
            written.add(t)
            continue
        if op == "HMR":
            t = p[2]
            dep[t] = 2 | cm
            written.add(t)
            continue
        if first_gate is None and op in ("CX", "CCX", "CZ", "Z", "R", "SWAP"):
            first_gate = n
        counts.setdefault(op, collections.Counter())[cm] += 1
        if op in ("Z", "CZ") and cm & 1:
            for t in p[1:]:
                qhist[op][t] += 1
out = {
    "lines": n,
    "first_quantum_gate_line": first_gate,
    "counts": {op: {str(k): v for k, v in c.items()} for op, c in counts.items()},
    "qubits_Z_E": qhist["Z"].most_common(),
    "qubits_CZ_E": qhist["CZ"].most_common(),
}
json.dump(out, open(sys.argv[2], "w"))
for op in ("CCX", "CCZ", "CSWAP", "Z", "CZ", "CX"):
    print(op, out["counts"].get(op))
