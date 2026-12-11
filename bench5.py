#!/usr/bin/env python3
"""Round 5: union-by-size without tuple swap vs nosize."""
import random
import time
import sys
sys.path.insert(0, "/home/hatch/workspace/makefun/mst-entry")
from bench import (gen_dense, gen_repeated, gen_chain, gen_star,
                   gen_disconnected, PRACTICE)
from bench3 import prep, k_halving, k_nosize


def k_size_noswap(edges, n):
    par = list(range(n))
    sz = [1] * n
    total = taken = 0
    need = n - 1
    for key in edges:
        u = (key >> 17) & 131071
        v = key & 131071
        ru = u
        while par[ru] != ru:
            par[ru] = par[par[ru]]
            ru = par[ru]
        rv = v
        while par[rv] != rv:
            par[rv] = par[par[rv]]
            rv = par[rv]
        if ru != rv:
            if sz[ru] < sz[rv]:
                par[ru] = rv
                sz[rv] += sz[ru]
            else:
                par[rv] = ru
                sz[ru] += sz[rv]
            total += key >> 34
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def main():
    rng = random.Random(20261211)
    tests = {"practice": open(PRACTICE, "rb").read()}
    for name, gen in [("dense", gen_dense), ("repeated", gen_repeated),
                      ("chain", gen_chain), ("star", gen_star),
                      ("disconnected", gen_disconnected)]:
        tests[name] = gen(rng).encode()
    prepped = {name: prep(data) for name, data in tests.items()}
    variants = [("size+swap", k_halving), ("nosize", k_nosize),
                ("size+noswap", k_size_noswap)]
    for name, (n, edges) in prepped.items():
        print(f"\n== {name} (n={n}, edges={len(edges)}) ==")
        answers = {}
        for vname, fn in variants:
            best = None
            ans = None
            for _ in range(7):
                t0 = time.perf_counter()
                ans = fn(edges, n)
                dt = time.perf_counter() - t0
                best = dt if best is None else min(best, dt)
            answers[vname] = ans
            print(f"   {vname:12s} {best*1000:7.1f} ms  ans={ans}")
        assert len(set(answers.values())) == 1, answers


if __name__ == "__main__":
    main()
