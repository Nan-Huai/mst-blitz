#!/usr/bin/env python3
"""Benchmark Kruskal variants on generated hidden-test-shaped inputs.

Generates (seeded) synthetic tests resembling the 8 hidden shapes and
times several implementation variants end-to-end (in-process, no
interpreter start) plus a stage breakdown of the current main.py.
"""
import random
import time

PRACTICE = "/home/hatch/workspace/makefun/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit/examples/input/p1-practice.in"


def gen_dense(rng):
    n = 390
    lines = [f"{n} 77865"]
    for u in range(n):
        for v in range(u + 1, n):
            lines.append(f"{u} {v} {rng.randrange(2**62)}")
    for _ in range(2000):
        u, v = rng.sample(range(n), 2)
        lines.append(f"{u} {v} {rng.randrange(2**62)}")
    for _ in range(10):
        u = rng.randrange(n)
        lines.append(f"{u} {u} {rng.randrange(2**62)}")
    return "\n".join(lines) + "\n"


def gen_repeated(rng):
    n, m = 27720, 87120
    lines = [f"{n} {m}"]
    # spanning tree first so it is connected
    for v in range(1, n):
        lines.append(f"{rng.randrange(v)} {v} {rng.choice((1, 2, 3))}")
    for _ in range(m - (n - 1)):
        u, v = rng.sample(range(n), 2)
        lines.append(f"{u} {v} {rng.choice((1, 2, 3))}")
    return "\n".join(lines) + "\n"


def gen_chain(rng):
    n = 49800
    order = list(range(n))
    rng.shuffle(order)
    lines = [f"{n} {49800 - 1 + 9201}"]
    for i in range(n - 1):
        lines.append(f"{order[i]} {order[i+1]} {rng.randrange(2**62)}")
    for _ in range(9201):
        a = rng.randrange(n - 1)
        b = rng.randrange(a + 1, min(n, a + 50))
        lines.append(f"{order[a]} {order[b]} {rng.randrange(2**62)}")
    return "\n".join(lines) + "\n"


def gen_star(rng):
    n = 39600
    lines = [f"{n} {39600 - 1 + 18480}"]
    for v in range(1, n):
        lines.append(f"0 {v} {rng.randrange(2**62)}")
    for _ in range(18480):
        u, v = rng.sample(range(1, n), 2)
        lines.append(f"{u} {v} {rng.randrange(2**62)}")
    return "\n".join(lines) + "\n"


def gen_disconnected(rng):
    n = 49800
    lines = [f"{n} 59000"]
    half = n // 2
    for _ in range(59000):
        comp = rng.randrange(2)
        lo = 0 if comp == 0 else half
        u = rng.randrange(lo, lo + half)
        v = rng.randrange(lo, lo + half)
        lines.append(f"{u} {v} {rng.randrange(10**rng.randrange(1, 20))}")
    return "\n".join(lines) + "\n"


# ---- variant implementations (take raw bytes, return answer) ----

def v_packed(data):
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
    parent = list(range(n))
    size = [1] * n
    par, sz = parent, size
    total = taken = 0
    need = n - 1
    for key in edges:
        w = key >> 34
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
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def v_tuple(data):
    nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    it = iter(nums)
    next(it); next(it)
    edges = [(w, u, v) for u, v, w in zip(it, it, it) if u != v]
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    par, sz = parent, size
    total = taken = 0
    need = n - 1
    for w, u, v in edges:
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
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def v_tuple_key(data):
    """(w, packed_uv) tuples; sort compares w then packed int."""
    nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    it = iter(nums)
    next(it); next(it)
    edges = [(w, (u << 17) | v) for u, v, w in zip(it, it, it) if u != v]
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    par, sz = parent, size
    total = taken = 0
    need = n - 1
    for w, p in edges:
        u = p >> 17
        v = p & 131071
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
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def v_packed_noloopfilter(data):
    """Packed, but keep self-loops (they are skipped in the loop instead)."""
    nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    it = iter(nums)
    next(it); next(it)
    edges = [(w << 34) | (u << 17) | v for u, v, w in zip(it, it, it)]
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    par, sz = parent, size
    total = taken = 0
    need = n - 1
    for key in edges:
        u = (key >> 17) & 131071
        v = key & 131071
        if u == v:
            continue
        w = key >> 34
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
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def stage_breakdown(data):
    t0 = time.perf_counter()
    nums = list(map(int, data.split()))
    t1 = time.perf_counter()
    n, m = nums[0], nums[1]
    it = iter(nums)
    next(it); next(it)
    edges = [(w << 34) | (u << 17) | v for u, v, w in zip(it, it, it) if u != v]
    t2 = time.perf_counter()
    edges.sort()
    t3 = time.perf_counter()
    return (t1 - t0, t2 - t1, t3 - t2)


def main():
    rng = random.Random(20261211)
    tests = {}
    tests["practice"] = open(PRACTICE, "rb").read()
    for name, gen in [("dense", gen_dense), ("repeated", gen_repeated),
                      ("chain", gen_chain), ("star", gen_star),
                      ("disconnected", gen_disconnected)]:
        tests[name] = gen(rng).encode()
        print(f"generated {name}: {len(tests[name])/1e6:.2f} MB")

    variants = [("packed", v_packed), ("tuple", v_tuple),
                ("tuple_key", v_tuple_key), ("packed_keep_loops", v_packed_noloopfilter)]
    for name, data in tests.items():
        print(f"\n== {name} ({len(data.splitlines())-1} edges) ==")
        pb, pe, ps = stage_breakdown(data)
        print(f"   stages: parse {pb*1000:.1f} ms, pack {pe*1000:.1f} ms, sort {ps*1000:.1f} ms")
        answers = {}
        for vname, fn in variants:
            best = None
            ans = None
            for _ in range(3):
                t0 = time.perf_counter()
                ans = fn(data)
                dt = time.perf_counter() - t0
                best = dt if best is None else min(best, dt)
            answers[vname] = ans
            print(f"   {vname:18s} {best*1000:7.1f} ms  ans={ans}")
        assert len(set(answers.values())) == 1, f"variant answers differ: {answers}"


if __name__ == "__main__":
    main()
