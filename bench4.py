#!/usr/bin/env python3
"""Round 4: negative-size-in-parent union-find vs halving+size vs nosize."""
import random
import time
import sys
sys.path.insert(0, "/home/hatch/workspace/makefun/mst-entry")
from bench import (gen_dense, gen_repeated, gen_chain, gen_star,
                   gen_disconnected, PRACTICE)
from bench3 import prep, k_halving, k_nosize


def k_neg2(edges, n):
    par = [-1] * n
    total = taken = 0
    need = n - 1
    for key in edges:
        u = (key >> 17) & 131071
        v = key & 131071
        ru = u
        while par[ru] >= 0:
            p = par[ru]
            par[ru] = par[p] if par[p] >= 0 else p
            ru = par[ru]
        rv = v
        while par[rv] >= 0:
            p = par[rv]
            par[rv] = par[p] if par[p] >= 0 else p
            rv = par[rv]
        if ru != rv:
            if par[ru] > par[rv]:  # more negative = bigger
                ru, rv = rv, ru
            par[ru] += par[rv]
            par[rv] = ru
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
    variants = [("halving+size", k_halving), ("nosize", k_nosize),
                ("neg-size", k_neg2)]
    for name, (n, edges) in prepped.items():
        print(f"\n== {name} (n={n}, edges={len(edges)}) ==")
        answers = {}
        for vname, fn in variants:
            best = None
            ans = None
            for _ in range(5):
                t0 = time.perf_counter()
                ans = fn(edges, n)
                dt = time.perf_counter() - t0
                best = dt if best is None else min(best, dt)
            answers[vname] = ans
            print(f"   {vname:14s} {best*1000:7.1f} ms  ans={ans}")
        assert len(set(answers.values())) == 1, answers


if __name__ == "__main__":
    main()
