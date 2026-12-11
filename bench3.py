#!/usr/bin/env python3
"""Round 3: union-find micro-variants on the same synthetic tests."""
import random
import time
import sys
sys.path.insert(0, "/home/hatch/workspace/makefun/mst-entry")
from bench import (gen_dense, gen_repeated, gen_chain, gen_star,
                   gen_disconnected, PRACTICE)


def prep(data):
    it = map(int, data.split())
    n = next(it)
    m = next(it)
    edges = [(w << 34) | (u << 17) | v for u, v, w in zip(it, it, it) if u != v]
    edges.sort()
    return n, edges


def k_halving(edges, n):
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
                ru, rv = rv, ru
            par[rv] = ru
            sz[ru] += sz[rv]
            total += key >> 34
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def k_halving_cached(edges, n):
    par = list(range(n))
    sz = [1] * n
    total = taken = 0
    need = n - 1
    for key in edges:
        u = (key >> 17) & 131071
        v = key & 131071
        ru = u
        while True:
            p = par[ru]
            if p == ru:
                break
            par[ru] = par[p]
            ru = par[ru]
        rv = v
        while True:
            p = par[rv]
            if p == rv:
                break
            par[rv] = par[p]
            rv = par[rv]
        if ru != rv:
            if sz[ru] < sz[rv]:
                ru, rv = rv, ru
            par[rv] = ru
            sz[ru] += sz[rv]
            total += key >> 34
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def k_fullcompress(edges, n):
    """Two-pass find: climb to root, then compress whole path."""
    par = list(range(n))
    sz = [1] * n
    total = taken = 0
    need = n - 1
    for key in edges:
        u = (key >> 17) & 131071
        v = key & 131071
        ru = u
        while par[ru] != ru:
            ru = par[ru]
        while par[u] != ru:
            par[u], u = ru, par[u]
        rv = v
        while par[rv] != rv:
            rv = par[rv]
        while par[v] != rv:
            par[v], v = rv, par[v]
        if ru != rv:
            if sz[ru] < sz[rv]:
                ru, rv = rv, ru
            par[rv] = ru
            sz[ru] += sz[rv]
            total += key >> 34
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def k_nosize(edges, n):
    """Union by attaching smaller-index root under larger-index (no size array)."""
    par = list(range(n))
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
            if ru < rv:
                ru, rv = rv, ru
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
    variants = [("halving", k_halving), ("halving_cached", k_halving_cached),
                ("fullcompress", k_fullcompress), ("nosize", k_nosize)]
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
            print(f"   {vname:16s} {best*1000:7.1f} ms  ans={ans}")
        assert len(set(answers.values())) == 1, answers


if __name__ == "__main__":
    main()
