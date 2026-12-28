"""Route check: would the joint range test make the arm hit itself or the base?

What this program does
    It reads the swing angles from joint_range_test.py and works out where every part of the arm would be along the way,
    in steps of 5 degrees. It then looks for parts that overlap and for parts that come too close to the base.

Why
    joint_range_test.py lets the arm's parts pass through each other, so it would not notice such a crash.

How to run it (PowerShell, from the project's main folder). It takes a few seconds and needs no simulator.
    C:/dev/IsaacLab/.venv/Scripts/python.exe sim/route_check.py

How to read the result
    OK     no problem found for that joint
    CHECK  parts overlap, or a part comes within 10 mm of the base's height: choose a smaller swing

Each part is treated as if it were shrink-wrapped (its "convex hull"). That is slightly bigger than the real part, so the
check errs on the safe side. Parts joined by a hinge always touch, so they are not compared with each other.
"""
import ast
from pathlib import Path

import numpy as np

from arm_model import PARTS, overlap, place

# Read SWING from the test script without running it, so the two files can never disagree.
source = ast.parse((Path(__file__).resolve().parent / "joint_range_test.py").read_text(encoding="utf-8"))
SWING = next(ast.literal_eval(n.value) for n in source.body
             if isinstance(n, ast.Assign) and n.targets[0].id == "SWING")

# Swing each joint in turn, as the test does, and look for trouble every 5 degrees.
problems = 0
for j, swing in enumerate(SWING):
    lowest, hits = np.inf, {}
    for deg in np.arange(-swing, swing + 1, 5):
        q = np.zeros(6)
        q[j] = np.radians(deg)
        parts = place(q)
        lowest = min(lowest, min(p[:, 2].min() for p in parts[2:]))
        for a in range(7):                       # compare every pair of parts not joined by a hinge
            for b in range(a + 2, 7):
                if overlap(parts[a], parts[b]):
                    hits.setdefault(f"{PARTS[a]}-{PARTS[b]}", []).append(int(deg))
    bad = lowest < 0.01 or bool(hits)
    problems += bad
    print(f"{'CHECK' if bad else 'OK':5s} joint{j + 1} +/-{swing}: lowest moving part {lowest * 1000:.0f} mm above the mount; "
          f"overlaps {hits or 'none'}")
print("SUMMARY:", problems, "joint(s) to look at")
