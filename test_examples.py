#!/usr/bin/env python3
"""Run main.py over every public example and check outputs + wall time.

Usage: python3 test_examples.py [main.py path]
"""
import subprocess
import sys
import time
from pathlib import Path

KIT = Path.home() / "workspace/makefun/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit"
MAIN = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "main.py"
TMP = Path("/tmp/mst-test")
TMP.mkdir(exist_ok=True)

cases = []
for inp in sorted((KIT / "examples/input").glob("*.in")):
    ref = KIT / "examples/reference" / (inp.stem + ".out")
    cases.append((inp, ref))

ok = True
for inp, ref in cases:
    out = TMP / (inp.stem + ".out")
    t0 = time.perf_counter()
    r = subprocess.run(
        [sys.executable, str(MAIN), str(inp), str(out)],
        capture_output=True, text=True,
    )
    dt = time.perf_counter() - t0
    got = out.read_text().strip() if out.exists() else "<missing>"
    want = ref.read_text().strip()
    status = "OK " if got == want and r.returncode == 0 else "FAIL"
    if status == "FAIL":
        ok = False
    print(f"{status} {inp.stem:14s} {dt*1000:7.1f} ms  got={got} want={want}"
          + ("" if r.returncode == 0 else f" rc={r.returncode} err={r.stderr[:200]}"))
print("ALL PASS" if ok else "SOME FAILED")
