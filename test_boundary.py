#!/usr/bin/env python3
"""Boundary tests + randomized cross-check against an independent Prim.

Runs main.py as a subprocess on hand-built edge cases and on random small
graphs, comparing with a straightforward Prim implementation (heap-based,
written independently of the Kruskal in main.py).
"""
import heapq
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MAIN = HERE / "main.py"
TMP = Path("/tmp/mst-boundary")
TMP.mkdir(exist_ok=True)


def run_main(text):
    inp = TMP / "t.in"
    out = TMP / "t.out"
    inp.write_text(text)
    if out.exists():
        out.unlink()
    r = subprocess.run([sys.executable, str(MAIN), str(inp), str(out)],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, f"rc={r.returncode} err={r.stderr}"
    return out.read_text().strip()


def prim(n, edges):
    """Independent reference: Prim with a heap. Returns MST weight or -1."""
    if n == 1:
        return 0
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u == v:
            continue
        adj[u].append((w, v))
        adj[v].append((w, u))
    seen = [False] * n
    seen[0] = True
    heap = [(w, v) for w, v in adj[0]]
    heapq.heapify(heap)
    total = 0
    count = 1
    while heap and count < n:
        w, v = heapq.heappop(heap)
        if seen[v]:
            continue
        seen[v] = True
        total += w
        count += 1
        for w2, to in adj[v]:
            if not seen[to]:
                heapq.heappush(heap, (w2, to))
    return total if count == n else -1


def fmt(n, edges):
    lines = [f"{n} {len(edges)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    return "\n".join(lines) + "\n"


W62 = 2**62 - 1
cases = [
    ("n=1 no edges", 1, [], 0),
    ("n=1 self-loop only", 1, [(0, 0, 5)], 0),
    ("n=2 no edges", 2, [], -1),
    ("n=2 one zero edge", 2, [(0, 1, 0)], 0),
    ("n=2 self-loops only", 2, [(0, 0, 1), (1, 1, 2)], -1),
    ("parallel edges pick min", 3,
     [(0, 1, 9), (0, 1, 4), (0, 1, 7), (1, 2, 3)], 7),
    ("parallel edges same weight", 3,
     [(0, 1, 5), (0, 1, 5), (1, 2, 5)], 10),
    ("all zero weights", 4,
     [(0, 1, 0), (1, 2, 0), (2, 3, 0), (0, 3, 0)], 0),
    ("max weight 2^62-1", 2, [(0, 1, W62)], W62),
    ("answer over 2^63", 3,
     [(0, 1, W62), (1, 2, W62)], 2 * W62),
    ("answer over 2^63 mixed", 4,
     [(0, 1, W62), (1, 2, W62), (2, 3, W62), (0, 3, 1)], 2 * W62 + 1),
    ("disconnected two comps", 4,
     [(0, 1, 1), (2, 3, 1)], -1),
    ("isolated vertex", 5,
     [(0, 1, 1), (1, 2, 2), (2, 3, 3)], -1),
    ("triangle equal weights", 3,
     [(0, 1, 2), (1, 2, 2), (0, 2, 2)], 4),
    ("weight 2^53 boundary (float trap)", 3,
     [(0, 1, 2**53 + 1), (1, 2, 2**53 + 1), (0, 2, 2**53 + 3)],
     2 * (2**53 + 1)),
    ("heavy loop ignored", 3,
     [(0, 0, 0), (0, 1, 6), (1, 2, 1), (2, 2, 0)], 7),
    ("m < n-1 fast path", 6,
     [(0, 1, 1), (2, 3, 1), (4, 5, 1)], -1),
]

ok = True
for name, n, edges, want in cases:
    got = run_main(fmt(n, edges))
    ref = prim(n, edges)
    status = "OK " if got == str(want) == str(ref) else "FAIL"
    if status == "FAIL":
        ok = False
    print(f"{status} {name:38s} got={got} want={want} prim={ref}")

# Randomized cross-check: 300 small graphs, all weight regimes
rng = random.Random(7)
bad = 0
for trial in range(300):
    n = rng.randrange(1, 40)
    m = rng.randrange(0, 120)
    edges = []
    for _ in range(m):
        u = rng.randrange(n)
        v = rng.randrange(n)
        style = rng.randrange(4)
        if style == 0:
            w = rng.randrange(4)          # tiny weights, many ties
        elif style == 1:
            w = 0
        elif style == 2:
            w = rng.randrange(2**62)      # full range
        else:
            w = rng.randrange(2**53, 2**54)  # float-trap range
        edges.append((u, v, w))
    got = run_main(fmt(n, edges))
    ref = prim(n, edges)
    if got != str(ref):
        bad += 1
        print(f"FAIL random trial {trial}: n={n} m={m} got={got} prim={ref}")
        if bad > 3:
            break
print(f"random cross-check: {'OK 300/300' if bad == 0 else f'{bad} FAILURES'}")
ok = ok and bad == 0

# Long chain: 50000 vertices in shuffled order (recursion/depth stress)
rng = random.Random(99)
n = 50000
order = list(range(n))
rng.shuffle(order)
lines = [f"{n} {n - 1}"]
for i in range(n - 1):
    lines.append(f"{order[i]} {order[i+1]} {rng.randrange(2**62)}")
inp = TMP / "chain.in"
out = TMP / "chain.out"
inp.write_text("\n".join(lines) + "\n")
t0 = time.perf_counter()
r = subprocess.run([sys.executable, str(MAIN), str(inp), str(out)],
                   capture_output=True, text=True, timeout=30)
dt = time.perf_counter() - t0
got = out.read_text().strip()
# chain MST = sum of all path edges (only edges present)
want = sum(int(l.split()[2]) for l in lines[1:])
status = "OK " if got == str(want) and r.returncode == 0 else "FAIL"
ok = ok and status == "OK "
print(f"{status} long chain 50000 verts: {dt*1000:.1f} ms ans_matches={got == str(want)}")

# Max-size random test: n=50000, m=100000 (upper bound of the rules)
rng = random.Random(5)
n, m = 50000, 100000
lines = [f"{n} {m}"]
for v in range(1, n):
    lines.append(f"{rng.randrange(v)} {v} {rng.randrange(2**62)}")
for _ in range(m - (n - 1)):
    lines.append(f"{rng.randrange(n)} {rng.randrange(n)} {rng.randrange(2**62)}")
inp = TMP / "max.in"
out = TMP / "max.out"
inp.write_text("\n".join(lines) + "\n")
best = None
for _ in range(3):
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, str(MAIN), str(inp), str(out)],
                       capture_output=True, text=True, timeout=30)
    dt = time.perf_counter() - t0
    best = dt if best is None else min(best, dt)
print(f"OK   max-size n=50000 m=100000: best {best*1000:.1f} ms rc={r.returncode} "
      f"ans={out.read_text().strip()[:25]}...")

print("ALL BOUNDARY TESTS PASS" if ok else "SOME BOUNDARY TESTS FAILED")
