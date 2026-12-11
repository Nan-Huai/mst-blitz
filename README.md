[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Nan-Huai/mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Nan-Huai/mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
<sub>Entered on [make.fun](https://make.fun/?ref=hc1jzcsx&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>

# Minimum Spanning Tree Blitz — entry

- `main.py` — the entry. Python 3.13, standard library only.
  Reads `/input/<id>.in`, writes the MST total weight (or `-1`) to
  `/output/<id>.out`. For local runs: `python3 main.py <input.in> <output.out>`.
- `test_examples.py` — runs all 7 public examples, checks outputs, prints
  wall time per case.
- `test_boundary.py` — 17 hand-built edge cases + 300 random graphs
  cross-checked against an independent heap Prim + a 50,000-vertex chain
  + a max-size (n=50000, m=100000) timing test.
- `bench.py` / `bench2.py` / `bench3.py` / `bench4.py` / `bench5.py` —
  optimization rounds (parse / sort encoding / union-find variants) on
  synthetic tests shaped like the 8 hidden tests.

Algorithm: Kruskal. Edges packed into one int `(w << 34) | (u << 17) | v`
so the sort compares ints; iterative union-find with path halving and
union by size; stops once n-1 edges are taken; self-loops dropped before
the sort; exact Python ints throughout (no floats).

Status: all 7 public examples pass; practice test ~121 ms wall
(cap 1500 ms).
