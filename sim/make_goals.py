"""Goal maker: prepare the list of places where the arm will practise holding the ring.

What this program does
    1. Picks a random spot in the area where the buzz wire track will be, and a random direction for the ring to face.
    2. Works out the joint angles that put the ring there. If the arm cannot do it safely, the spot is thrown away.
    3. Repeats until there are enough, and saves them all in one file, ring_goals.npz.

Why
    If training used any random spot, some would be impossible to reach. The arm would be marked down for failing at
    something nobody could do. Every goal in this list is known to be possible.

    The list is split in two, like homework and an exam. The arm practises on the "train" goals. The "test" goals are
    kept back, to check later that it learned the skill and did not just memorise the practice goals.

How to run it (PowerShell, from the project's main folder). Run it once, and again if the design in buzz_track.py changes.
    C:/dev/IsaacLab/.venv/Scripts/python.exe sim/make_goals.py

Words used below
    Goal        A place for the middle of the ring, plus the way the ring should be turned.
    Heading     The direction in which the track would pass through the ring.
    Quaternion  Four numbers (x, y, z, w) that describe which way something is turned. The simulator uses these.

Units and directions
    Metres and radians, as in arm_model.py. x points forward from the arm, y to its left, z up.
"""
import math
from pathlib import Path

import numpy as np
from trimesh.transformations import quaternion_from_matrix

from arm_model import LIMITS, overlap, part_poses, place
from buzz_track import HALF_ANGLE, HEIGHT, RADIUS, STICK, TABLE_Z, make_plan, solve_pose

FILE = Path(__file__).resolve().parent / "ring_goals.npz"      # not stored in Git: this program can always remake it
COUNTS = {"train": 4000, "test": 500}                           # how many goals of each kind

# The area to practise in: a little more than the track in buzz_track.py needs.
RADIUS_SPREAD = 0.030           # up to 30 mm nearer or further than the track's average distance
HEIGHT_SPREAD = 0.025           # up to 25 mm higher or lower than the track's average height
TURN = math.radians(40)         # the ring may face up to 40 degrees left or right of the direction around the arm
SLOPE = math.radians(35)        # and up to 35 degrees up or down

LIMIT_MARGIN = math.radians(5)  # keep every joint at least this far from its limit
CLEARANCE = 0.005               # keep moving parts at least 5 mm above the top of the printed base


def is_safe(q) -> bool:
    """Check that the arm does not hit itself or come too low in this pose.

    Args:
        q: The six joint angles.
    """
    if np.minimum(q - LIMITS[:, 0], LIMITS[:, 1] - q).min() < LIMIT_MARGIN:
        return False
    parts = place(q)
    if min(p[:, 2].min() for p in parts[2:]) < CLEARANCE:
        return False
    # Parts joined by a hinge always touch, so only parts further apart are compared.
    return not any(overlap(parts[a], parts[b]) for a in range(7) for b in range(a + 2, 7))


def make_goals(count: int) -> tuple[np.ndarray, np.ndarray, int]:
    """Find random goals that the arm can reach safely.

    Args:
        count: How many goals to find.

    Returns:
        The goals (7 numbers each: the ring's position, then its quaternion), the joint angles that reach them, and how
        many spots were tried.
    """
    rng = np.random.default_rng(0)      # a fixed starting point for the random numbers, so every run gives the same list
    plan = make_plan()                  # the known way to follow the track: good first guesses for nearby spots
    plan_flanges = [part_poses(q)[-1] for q in plan]
    plan_rings = np.array([f[:3, 3] + STICK * f[:3, 2] for f in plan_flanges])
    # The ring can go onto the track either way round. Always use the way the plan uses.
    middle = plan_flanges[len(plan) // 2]
    way_round = 1.0 if middle[1, 0] > 0 else -1.0

    goals, joints, tried = [], [], 0
    while len(goals) < count:
        tried += 1
        around = math.radians(HALF_ANGLE) * rng.uniform(-1, 1)
        r = RADIUS + RADIUS_SPREAD * rng.uniform(-1, 1)
        point = np.array([r * math.cos(around), r * math.sin(around),
                          TABLE_Z + HEIGHT + HEIGHT_SPREAD * rng.uniform(-1, 1)])
        facing = around + math.pi / 2 + TURN * rng.uniform(-1, 1)       # 90 degrees more: around the arm, not away from it
        slope = SLOPE * rng.uniform(-1, 1)
        heading = np.array([math.cos(slope) * math.cos(facing), math.cos(slope) * math.sin(facing), math.sin(slope)])

        guess = plan[np.linalg.norm(plan_rings - point, axis=1).argmin()]
        q, off = solve_pose(point, way_round * heading, guess)
        if off > 1e-4 or not is_safe(q):
            continue
        flange = part_poses(q)[-1]
        w, x, y, z = quaternion_from_matrix(flange)                     # trimesh puts w first; Isaac Lab wants it last
        goals.append([*(flange[:3, 3] + STICK * flange[:3, 2]), x, y, z, w])
        joints.append(q)
    return np.array(goals), np.array(joints), tried


def main() -> None:
    """Make both lists, save them, and print a short report."""
    total = sum(COUNTS.values())
    goals, joints, tried = make_goals(total)
    split = COUNTS["train"]
    np.savez(FILE, train_goals=goals[:split], train_joints=joints[:split],
             test_goals=goals[split:], test_joints=joints[split:])
    print(f"Kept {total} of {tried} random spots ({100 * total / tried:.0f}%): "
          f"{split} to practise on, {total - split} for testing.")
    print("Joint angles used, in degrees (joints 1 to 6):")
    print("  lowest  " + "  ".join(f"{v:6.0f}" for v in np.degrees(joints.min(axis=0))))
    print("  highest " + "  ".join(f"{v:6.0f}" for v in np.degrees(joints.max(axis=0))))
    print(f"Saved to {FILE}")


if __name__ == "__main__":
    main()
