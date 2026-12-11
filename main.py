#!/usr/bin/env python3
"""Minimum Spanning Tree Blitz - fastest solver.

Reads one graph from /input/<id>.in (the only file in /input) and writes
the MST total weight (or -1 if disconnected) to /output/<id>.out.

Usage (grading):  python3 main.py
Usage (local):    python3 main.py <input.in> <output.out>

Algorithm: Kruskal with an iterative union-find (path halving + union by
size). Edges are packed into a single int so the sort compares ints only.

Edge packing: key = (w << 34) | (u << 17) | v. Vertices are < 2**16
(n <= 50000), so 17 bits per endpoint is enough, and w < 2**62, so the
key stays < 2**96 and sorts by weight first, then u, then v. All weights
and the total stay exact Python ints - no floats anywhere.
"""

import os
import sys


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        data = f.read()
    # Parse lazily: the int() conversion happens inside the pack
    # comprehension, so no intermediate list of ints is ever built.
    it = map(int, data.split())
    n = next(it)
    m = next(it)

    if n == 1:
        ans = 0
    elif m < n - 1:
        # Fewer edges than a spanning tree needs: cannot be connected.
        ans = -1
    else:
        # Pack edges as single ints; self-loops can never join a tree,
        # so drop them before the sort.
        edges = [
            (w << 34) | (u << 17) | v
            for u, v, w in zip(it, it, it)
            if u != v
        ]
        edges.sort()

        parent = list(range(n))
        size = [1] * n
        par = parent
        sz = size

        total = 0
        taken = 0
        need = n - 1
        for key in edges:
            u = (key >> 17) & 131071
            v = key & 131071
            # find(u) with path halving, inlined
            ru = u
            while par[ru] != ru:
                par[ru] = par[par[ru]]
                ru = par[ru]
            # find(v) with path halving, inlined
            rv = v
            while par[rv] != rv:
                par[rv] = par[par[rv]]
                rv = par[rv]
            if ru != rv:
                # union by size; w decoded only when the union succeeds
                if sz[ru] < sz[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                sz[ru] += sz[rv]
                total += key >> 34
                taken += 1
                if taken == need:
                    break
        ans = total if taken == need else -1

    with open(out_path, "w") as f:
        f.write(str(ans))
        f.write("\n")


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = "/input"
        out_dir = "/output"
        names = os.listdir(in_dir)
        in_name = names[0]
        in_path = os.path.join(in_dir, in_name)
        stem = in_name[:-3] if in_name.endswith(".in") else in_name
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, stem + ".out")
    solve(in_path, out_path)


if __name__ == "__main__":
    main(sys.argv)
