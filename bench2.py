#!/usr/bin/env python3
"""Round 2: lazy-parse + lazy-w-decode variants vs v1 packed."""
import random
import time
import sys
sys.path.insert(0, "/home/hatch/workspace/makefun/mst-entry")
from bench import (gen_dense, gen_repeated, gen_chain, gen_star,
                   gen_disconnected, v_packed, PRACTICE)


def kruskal(edges, n):
    parent = list(range(n))
    size = [1] * n
    par, sz = parent, size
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
            total += key >> 34  # w decoded only on success
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def v_lazy(data):
    """No int list: map iterator fed straight into the pack comprehension."""
    it = map(int, data.split())
    n = next(it)
    m = next(it)
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    edges = [(w << 34) | (u << 17) | v for u, v, w in zip(it, it, it) if u != v]
    edges.sort()
    return kruskal(edges, n)


def v_lazy_list(data):
    """int list, but lazy w decode in kruskal."""
    nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    it = iter(nums)
    next(it); next(it)
    edges = [(w << 34) | (u << 17) | v for u, v, w in zip(it, it, it) if u != v]
    edges.sort()
    return kruskal(edges, n)


def v_packed_wlazy(data):
    """v1 but w decoded only when the union succeeds (kruskal above)."""
    return v_lazy_list(data)


def main():
    rng = random.Random(20261211)
    tests = {"practice": open(PRACTICE, "rb").read()}
    for name, gen in [("dense", gen_dense), ("repeated", gen_repeated),
                      ("chain", gen_chain), ("star", gen_star),
                      ("disconnected", gen_disconnected)]:
        tests[name] = gen(rng).encode()

    variants = [("v1_packed", v_packed), ("lazy_parse", v_lazy),
                ("lazy_w", v_lazy_list)]
    for name, data in tests.items():
        print(f"\n== {name} ==")
        answers = {}
        for vname, fn in variants:
            best = None
            ans = None
            for _ in range(5):
                t0 = time.perf_counter()
                ans = fn(data)
                dt = time.perf_counter() - t0
                best = dt if best is None else min(best, dt)
            answers[vname] = ans
            print(f"   {vname:12s} {best*1000:7.1f} ms  ans={ans}")
        assert len(set(answers.values())) == 1, answers


if __name__ == "__main__":
    main()
