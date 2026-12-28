"""Track maker: prepare many different random tracks for the arm to learn on.

What this program does
    1. Draws random numbers for a track: how far away, how high, how long, and how many waves of what size.
    2. Checks that the arm could follow the whole track. If not, it draws new numbers.
    3. Repeats until there are enough tracks, and saves them all in one file, random_tracks.npz.

Why
    An arm that only ever saw one track would memorise it. Seeing hundreds of shapes, it has to learn the skill of
    following a track. So the tracks are split into three sets:
        train        The arm practises on these. Only these change the policy.
        validation   For us: to compare saved policies and settings, and pick the best. The arm never learns from them.
        test         The final exam, used once at the very end. Choosing anything by its score would spoil it.

    Some tracks are a plain arc and others are very wavy, so there is always something easy to begin with.

How to run it (PowerShell, from the project's main folder). Run it once.
    C:/dev/IsaacLab/.venv/Scripts/python.exe sim/make_tracks.py

Is the arm told how to follow the tracks?
    No. The joint angles found in step 2 are only used to put the arm on the track at the start of a try. How to move
    from there is for the policy to learn.

Units and directions
    Metres and radians, as in arm_model.py. x points forward from the arm, y to its left, z up.
"""
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from arm_model import part_poses
from buzz_track import END_MARGIN, POST_R, STICK, TRACK_R, arm_hits, make_plan, obstacles, ring_gap, solve_pose, track_line
from make_goals import LIMITS, LIMIT_MARGIN

FILE = Path(__file__).resolve().parent / "random_tracks.npz"    # not stored in Git: this program can always remake it
# How many tracks of each kind. They are numbered in this order, so add new kinds at the end: then the others stay the same.
COUNTS = {"train": 600, "test": 100, "validation": 100}

LINE_POINTS = 128           # how many points describe a track
STOPS = 41                  # at how many places along a track the arm's pose is worked out

# The random choices. Each pair is the smallest and the largest value.
RADIUS_RANGE = (0.185, 0.210)           # average distance from the arm
HEIGHT_RANGE = (0.100, 0.125)           # average height above the table
HALF_ANGLE_RANGE = (32.0, 48.0)         # how far to each side it reaches, in degrees
SIDE_SIZE, UP_SIZE = 0.025, 0.020       # the largest waves: sideways, and up and down
WAVES_RANGE = (1.0, 3.0)                # how many waves
PLAIN = 0.15                            # this share of the tracks has no waves at all

STEEPEST = 45.0             # the steepest slope allowed, in degrees
SMALLEST_GAP = 0.015        # the ring must have at least this much space all round when it is centred
POST_GAP = 0.010            # and at least this much to the posts, which it comes close to where it turns around


def draw(rng) -> dict:
    """Choose random numbers for one track.

    Args:
        rng: The source of random numbers.
    """
    wild = 0.0 if rng.random() < PLAIN else rng.random()        # 0 is a plain arc, 1 has the largest waves
    return dict(
        radius=rng.uniform(*RADIUS_RANGE), height=rng.uniform(*HEIGHT_RANGE), half_angle=rng.uniform(*HALF_ANGLE_RANGE),
        side_wave=(SIDE_SIZE * wild * rng.uniform(0.5, 1), rng.uniform(*WAVES_RANGE), rng.uniform(0, 2 * math.pi)),
        up_wave=(UP_SIZE * wild * rng.uniform(0.5, 1), rng.uniform(*WAVES_RANGE), rng.uniform(0, 2 * math.pi)))


def follow(line, heading, along, base_plan) -> np.ndarray | None:
    """Find joint angles that carry the ring along a track, to prove that it can be done.

    Args:
        line: The points of the track.
        heading: The direction of the track at each point.
        along: The distance of each point from the start.
        base_plan: The plan for the design in buzz_track.py. It gives good first guesses.

    Returns:
        One row of six joint angles for each of the STOPS places, or None if the arm cannot do it safely.
    """
    flanges = [part_poses(q)[-1] for q in base_plan]
    rings = np.array([f[:3, 3] + STICK * f[:3, 2] for f in flanges])
    way_round = 1.0 if flanges[len(base_plan) // 2][1, 0] > 0 else -1.0     # which way round the ring goes on the track

    stops = np.linspace(END_MARGIN, along[-1] - END_MARGIN, STOPS)
    where = np.c_[[np.interp(stops, along, line[:, k]) for k in range(3)]].T
    way = np.c_[[np.interp(stops, along, heading[:, k]) for k in range(3)]].T
    way /= np.linalg.norm(way, axis=1, keepdims=True)

    plan = np.zeros((STOPS, 6))
    middle = STOPS // 2
    first = base_plan[np.linalg.norm(rings - where[middle], axis=1).argmin()]
    for order in (range(middle, STOPS), range(middle - 1, -1, -1)):         # from the middle out to each end
        guess = first if order[0] == middle else plan[middle]
        for i in order:
            plan[i], off = solve_pose(where[i], way_round * way[i], guess)
            jump = np.abs(plan[i] - guess).max() if i != middle else 0.0
            if off > 1e-4 or jump > 0.35:                                   # cannot reach, or a sudden jump
                return None
            guess = plan[i]
    if np.minimum(plan - LIMITS[:, 0], LIMITS[:, 1] - plan).min() < LIMIT_MARGIN:
        return None
    if min(ring_gap(part_poses(q)[-1], line) for q in plan) < SMALLEST_GAP:
        return None
    posts = obstacles(line)[len(line[::4]):]
    # ring_gap allows for the thickness of a track. A post is thicker, so correct for the difference.
    if min(ring_gap(part_poses(q)[-1], posts) for q in plan) + TRACK_R - POST_R < POST_GAP:
        return None
    return None if arm_hits(plan[::4], line) else plan


def make_track(job) -> tuple:
    """Make one track that the arm can follow.

    Args:
        job: The track's number, and the plan for the design in buzz_track.py. The number decides the random choices, so
            the same number always gives the same track.

    Returns:
        The track's points, directions and length, the joint angles that follow it, and how many draws were needed.
    """
    number, base_plan = job
    rng = np.random.default_rng([7, number])
    draws = 0
    while True:
        draws += 1
        settings = draw(rng)
        fine = track_line(401, **settings)
        if np.degrees(np.arcsin(np.abs(fine[1][:, 2]))).max() > STEEPEST:
            continue
        plan = follow(*fine, base_plan)
        if plan is not None:
            line, heading, along = track_line(LINE_POINTS, **settings)
            return line, heading, along[-1], plan, draws


def main(counts=COUNTS, file=FILE) -> None:
    """Make all the sets of tracks, save them, and print a short report.

    Args:
        counts: How many tracks of each kind.
        file: Where to save them.
    """
    base_plan = make_plan()
    total = sum(counts.values())
    with Pool(6) as helpers:                    # six copies of this program share the work
        lines, headings, lengths, plans, draws = map(
            np.array, zip(*helpers.map(make_track, [(i, base_plan) for i in range(total)], chunksize=4)))
    tables, start = {}, 0
    for name, count in counts.items():
        part = slice(start, start + count)
        start += count
        tables |= {f"{name}_lines": lines[part], f"{name}_headings": headings[part], f"{name}_lengths": lengths[part],
                   f"{name}_plans": plans[part]}
    np.savez(file, **tables)
    slopes = np.degrees(np.arcsin(np.abs(headings[:, :, 2]))).max(axis=1)
    print(f"Kept {total} of {draws.sum()} random tracks: " + ", ".join(f"{n} {name}" for name, n in counts.items()))
    print(f"  length          {lengths.min() * 1000:.0f} to {lengths.max() * 1000:.0f} mm")
    print(f"  steepest slope  {slopes.min():.0f} to {slopes.max():.0f} degrees")
    print(f"Saved to {file}")


if __name__ == "__main__":
    main()
