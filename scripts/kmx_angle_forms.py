"""Factor forms of the Toffolis of a dfthcsos angle_k loader (QCC-16, QCC-74).

Usage: kmx_angle_forms.py TEXT [ROWS] [SEL] [WORD]. Classical simulation of the circuit on the ROWS valid
addresses (bit vector per qubit; HMR resets to 0, phase gates ignored). The first SEL+... CCX that create
an ancilla and the selection bits span the "line space" F (functions the loader gets from CNOTs alone). For
each later CCX the two control functions are tested against the span of F and the products so far:
pure (both in F), chained (one or both need an earlier product), or word (a control is a word wire).
"""

import sys


def basis_add(basis: dict[int, int], v: int) -> bool:
    while v:
        t = v.bit_length() - 1
        if t in basis:
            v ^= basis[t]
        else:
            basis[t] = v
            return True
    return False


def inspan(basis: dict[int, int], v: int) -> bool:
    while v:
        t = v.bit_length() - 1
        if t not in basis:
            return False
        v ^= basis[t]
    return True


def main() -> None:
    rows = int(sys.argv[2]) if len(sys.argv) > 2 else 1219
    sel = int(sys.argv[3]) if len(sys.argv) > 3 else 11
    word = int(sys.argv[4]) if len(sys.argv) > 4 else 35
    full = (1 << rows) - 1
    val: dict[str, int] = {}
    for i in range(sel):
        val[f"q{i}"] = sum(((a >> i) & 1) << a for a in range(rows))
    g = lambda q: val.get(q, 0)  # noqa: E731
    fb: dict[int, int] = {}
    basis_add(fb, full)
    for i in range(sel):
        basis_add(fb, val[f"q{i}"])
    all_b = dict(fb)
    kinds: dict[str, int] = {}
    created = 0
    for ln in open(sys.argv[1]):
        p = ln.split()
        op = p[0]
        if len(p) >= 3 and p[-2] == "if":
            p = p[:-2]
        if op == "CX":
            val[p[2]] = g(p[2]) ^ g(p[1])
        elif op == "X":
            val[p[1]] = g(p[1]) ^ full
        elif op == "HMR":
            val[p[1]] = 0
        elif op == "CCX":
            a, b, t = p[1:4]
            u, v = g(a), g(b)
            ti = int(t[1:])
            is_word = sel <= ti < sel + word
            wired = [int(x[1:]) for x in (a, b) if sel <= int(x[1:]) < sel + word]
            if wired:
                k = "word-control"
            else:
                fu, fv = inspan(fb, u), inspan(fb, v)
                au, av = inspan(all_b, u), inspan(all_b, v)
                k = "pure-lines" if fu and fv else "chained" if au and av else "outside-span"
            key = ("to-word " if is_word else "to-anc ") + k
            kinds[key] = kinds.get(key, 0) + 1
            prod = u & v
            val[t] = g(t) ^ prod
            if not is_word:
                if basis_add(all_b, val[t]) and created < 82 and k == "pure-lines":
                    basis_add(fb, val[t])
                    created += 1
            else:
                basis_add(all_b, prod)
    print("lines dim", len(fb), "span of all products", len(all_b))
    for k, n in sorted(kinds.items()):
        print(k, n)


if __name__ == "__main__":
    main()
