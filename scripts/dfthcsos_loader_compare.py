"""Our matroid pair loader against the public loaders, on the public package's own words (QCC-16).

Usage: dfthcsos_loader_compare.py PACKAGE_DIR BATCHES TRIES. For each listed batch k of the package's
`submission.npz` words (J = 5, brot = 7, not sign extended), search cuts for `TRIES` rounds, plan the
paired products and build our loader, then print its Toffoli and qubit count next to the package's
`angle_k_<k>.kmb`. Prints `no plan` when the cuts found do not admit a perfect pairing. The words are
read as data; nothing from the package is copied into the repository.
"""

import sys
import time

import kickmix as km
import numpy as np

from dfthcsos_gen import loader as ld
from dfthcsos_gen import matroid as mt


def main() -> None:
    pkg = sys.argv[1]
    batches = [int(x) for x in sys.argv[2].split(",")]
    tries = int(sys.argv[3])
    words = np.load(f"{pkg}/submission.npz")["angle_words"]
    brot = 7
    deltas = ld.angle_deltas(words, 5)
    print("words", words.shape, "range", int(words.min()), int(words.max()), flush=True)
    for k in batches:
        pub = km.Circuit.from_file(f"{pkg}/angle_k_{k}.kmb")
        pub_t = pub.operation_statistics().num_toffoli_like
        t0 = time.time()
        delta = deltas[k]
        planes, h = mt.planes_for(delta, brot, 4, False)
        no = planes.shape[0]
        mats, _ = mt.cross_tensor(planes, h)
        parts = mt.make_parts(0)
        cuts = mt.search_cuts(mats, no, parts, tries, 0)
        ncuts = sum(len(c) for c in cuts)
        prods = mt.plan_products(planes, h, parts, cuts)
        if prods is None:
            print(
                f"batch {k}: public {pub_t} T, no plan (planes {no}, cuts {ncuts}, {time.time() - t0:.0f}s)"
            )
            continue
        circ = mt.build_pair_loader(delta, brot, 4, prods, sign_ext=False)
        ours = circ.operation_statistics().num_toffoli_like
        print(
            f"batch {k}: public {pub_t} T / {pub.num_qubits} q; ours {ours} T / {circ.num_qubits} q "
            f"(products {len(prods)}, planes {no}, cuts {ncuts}, unary {ld.unary_toffolis(delta)}, "
            f"{time.time() - t0:.0f}s)"
        )


if __name__ == "__main__":
    main()
