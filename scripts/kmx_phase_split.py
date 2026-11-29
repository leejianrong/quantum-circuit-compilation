"""Forward / scan / return split of a DQI circuit, and fixup density along the Toffoli timeline (QCC-63).

Usage: kmx_phase_split.py TEXT OUT.json [BUCKETS]

The scan is the interval of Toffoli-class gates that run under an E-derived condition (the 10 or 11 gates
per position). T before it is the forward pass, T after it the return. The timeline is cut into BUCKETS
equal slices of the Toffoli index; per slice we count HMR, Z, CZ and CX (the measurement-based fixups and
the linear work), and which qubits the Toffoli targets are, to see where the working set changes.
"""

import collections
import json
import sys

E_LIMIT = 49140
dep: dict[str, int] = collections.defaultdict(int)
written: set[str] = set()


def mask_of(bit: str) -> int:
    n = int(bit[1:])
    return 1 if n < E_LIMIT and bit not in written else dep[bit]


stack: list[int] = []
events: list[tuple[int, int, str]] = []  # (mask, instruction, op) for each T gate
tgt: list[int] = []  # target qubit of each T gate
fix: list[tuple[int, str]] = []  # (T index at the time, op) for HMR, Z, CZ
cx_at: list[int] = []
t = 0
n = 0
with open(sys.argv[1]) as f:
    for ln in f:
        p = ln.split()
        op = p[0]
        if op in ("REGISTER", "APPEND_TO_REGISTER"):
            continue
        n += 1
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
            tb = p[1]
            keep = mask_of(tb) if (op == "BIT_INVERT" or cm) else 0
            dep[tb] = keep | cm | (4 if (keep | cm) & 1 else 0)
            written.add(tb)
            continue
        if op == "HMR":
            dep[p[2]] = 2 | cm
            written.add(p[2])
        if op in ("CCX", "CCZ", "CSWAP"):
            events.append((cm, n, op))
            tgt.append(int(p[-1][1:]) if op == "CCX" else -1)
            t += 1 + (0)
        elif op in ("HMR", "Z", "CZ", "CX"):
            fix.append((t, op))
total = len(events)
scan = [i for i, (m, _, _) in enumerate(events) if m & 1]
a, b = scan[0], scan[-1]
buckets = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rows = []
cnt: list[collections.Counter] = [collections.Counter() for _ in range(buckets)]
for ti, op in fix:
    cnt[min(buckets - 1, ti * buckets // max(total, 1))][op] += 1
for k in range(buckets):
    lo, hi = k * total // buckets, (k + 1) * total // buckets
    tg = collections.Counter(x for x in tgt[lo:hi] if x >= 0)
    rows.append(
        {
            "t_from": lo,
            "t_to": hi,
            "scan": sum(1 for i in scan if lo <= i < hi),
            "targets": len(tg),
            **{op: cnt[k][op] for op in ("HMR", "Z", "CZ", "CX")},
        }
    )
out = {"total": total, "scan_first": a, "scan_last": b, "scan_count": len(scan), "buckets": rows}
json.dump(out, open(sys.argv[2], "w"))
print(f"T total {total}; scan gates {len(scan)} between T index {a} and {b}")
print(f"  before the scan {a}, inside (non-scan) {b - a + 1 - len(scan)}, after {total - b - 1}")
for r in rows:
    print(r)
