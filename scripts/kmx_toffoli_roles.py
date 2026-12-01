"""Which wires the Toffolis act on, per bucket of Toffolis (QCC-63).

Usage: kmx_toffoli_roles.py TEXT OUT.json [BUCKET_T]. S wires are the ones in the leading
APPEND_TO_REGISTER block (syndrome registers S0..S69). Per bucket: Toffoli-class gates whose target is
an S wire, with at least one S control, and with no S wire at all (pure ancilla arithmetic); plus the
distinct S wires touched. CSWAP counts its two swapped wires as targets.
"""

import json
import sys


def main() -> None:
    bucket = int(sys.argv[3]) if len(sys.argv) > 3 else 10000
    s_wires: set[str] = set()
    t = 0
    rows: list[dict] = []
    cur = {"tgt_s": 0, "ctl_s": 0, "anc": 0, "n": 0}
    seen: set[str] = set()

    def flush(i: int) -> None:
        rows.append({"t0": i * bucket, **cur, "s_wires": len(seen)})

    i = 0
    with open(sys.argv[1]) as f:
        for ln in f:
            p = ln.split()
            op = p[0]
            if op == "APPEND_TO_REGISTER":
                s_wires.add(p[1])
                continue
            if op not in ("CCX", "CCZ", "CSWAP"):
                continue
            if len(p) >= 3 and p[-2] == "if":
                p = p[:-2]
            w = p[1:]
            if op == "CCX":
                ctl, tgt = w[:2], w[2:]
            elif op == "CCZ":
                ctl, tgt = [], w
            else:
                ctl, tgt = w[:1], w[1:]
            hit = [x for x in w if x in s_wires]
            seen.update(hit)
            if any(x in s_wires for x in tgt):
                cur["tgt_s"] += 1
            elif any(x in s_wires for x in ctl):
                cur["ctl_s"] += 1
            else:
                cur["anc"] += 1
            cur["n"] += 1
            t += 1
            if t % bucket == 0:
                flush(i)
                i += 1
                cur = {"tgt_s": 0, "ctl_s": 0, "anc": 0, "n": 0}
                seen = set()
    if cur["n"]:
        flush(i)
    json.dump({"T": t, "s_wires_total": len(s_wires), "rows": rows}, open(sys.argv[2], "w"))
    print(f"T={t} S wires={len(s_wires)}")
    print("   bucket(T) tgt_in_S ctl_in_S ancilla S_wires_touched")
    for r in rows:
        print(f"{r['t0']:>12} {r['tgt_s']:>8} {r['ctl_s']:>8} {r['anc']:>7} {r['s_wires']:>6}")


if __name__ == "__main__":
    main()
