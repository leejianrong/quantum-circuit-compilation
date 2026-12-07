"""GF(2) rank of every plane of the cross tensor, per batch of the public words (QCC-16, QCC-74).

Usage: dfthcsos_plane_ranks.py (reads best/dfthcsos/submission.npz).
"""

import numpy as np

from dfthcsos_gen import loader as ld
from dfthcsos_gen import matroid as mt

words = np.load("best/dfthcsos/submission.npz")["angle_words"]
D = ld.angle_deltas(words, 5)


def rank2(M):
    M = M.copy() % 2
    r = 0
    for c in range(M.shape[1]):
        p = [i for i in range(r, M.shape[0]) if M[i, c]]
        if not p:
            continue
        M[[r, p[0]]] = M[[p[0], r]]
        for i in range(M.shape[0]):
            if i != r and M[i, c]:
                M[i] ^= M[r]
        r += 1
    return r


for k in range(15):
    planes, h = mt.planes_for(D[k], 7, 4, False)
    mats, anf = mt.cross_tensor(planes, h)
    rk = [rank2(anf[o][1:, 1:].astype(np.uint8)) for o in range(anf.shape[0])]
    print(k, len(rk), "sum ceil(r/2)", sum((r + 1) // 2 for r in rk), "ranks", rk)
