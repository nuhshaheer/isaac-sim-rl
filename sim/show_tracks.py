"""The five tracks to print, from Easy to Brutal. They all fit the same two posts.

What this program does
    1. Holds the numbers that describe the five tracks. Everything else is worked out from these numbers.
    2. Finds the joint angles that carry the ring along each track, to prove that the arm can follow it.
    3. Prints how long, how steep and how sharply bent each track is.

Why
    The policy cannot see the track: it is told where the track is, as numbers. So the printed track and the policy must use
    the same numbers. cad/track/build_rods.py makes the printed rods from this file, and pack_policy.py gives this file's
    tracks to the policy.

How to run it (PowerShell, from the project's main folder). It takes about 20 seconds and moves nothing.
    C:/dev/IsaacLab/.venv/Scripts/python.exe sim/show_tracks.py

How the shape works
    A track is an arc around the arm with two waves added: one towards and away from the arm, one up and down. Both waves fade
    out near the ends, so every track starts and ends at the same two points, in almost the same direction.

Units and directions
    Metres and radians, as in arm_model.py. x points forward from the arm, y to its left, z up.
"""
import math

import numpy as np
from arm_model import LIMITS, part_poses
from buzz_track import (END_MARGIN, HALF_ANGLE, HEIGHT, RADIUS, STICK, TABLE_Z, arm_hits, make_plan, ring_gap, ring_points,
                        solve_pose)
from make_goals import LIMIT_MARGIN
from make_tracks import LINE_POINTS

# For each track: the sideways wave (size each way, how many waves, where in the wave it starts), then the same for up and down.
TRACKS = {
    "easy": (0.0, 1.0, 0.0, 0.0, 1.0, 0.0),
    "medium": (0.010450839232519993, 1.0452751939024452, 0.30635373165265484,
               0.009996704460260287, 1.6523691115879877, 1.4734710535155595),
    "hard": (0.01894868911947089, 1.8392243398699473, 5.9548766706300675,
             0.012762073189988798, 1.9866319742094352, 4.95461615524434),
    "extra-hard": (0.022312721319013247, 2.7015444220772267, 2.596969695242666,
                   0.01681378167677059, 2.04139355556469, 3.9950252943722515),
    "brutal": (0.017815085454803824, 2.516105079741857, 1.435469753318694,
               0.015336667126700657, 2.7781588141144207, 5.041010133302791),
}
FADE = 0.12                 # the waves grow from nothing to full size over this part of the track at each end

STOPS = 121                 # at how many places along the track the arm's pose is worked out
BIGGEST_TURN = 0.30         # no joint may turn more than this from one place to the next (radians, 17 degrees)
RING_R = 0.020              # half the hole of the largest ring made for these tracks, 40 mm wide
SMALLEST_GAP = 0.004        # that ring must have at least this much space all round when it is centred


def show_line(name: str, count: int = LINE_POINTS) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Calculate the curve that runs through the middle of one of the five tracks.

    Args:
        name: Which track: a name from TRACKS.
        count: How many points to describe the curve with.

    Returns:
        The points, the direction of the track at each point, and the distance of each point from the start.
    """
    side, side_waves, side_start, up, up_waves, up_start = TRACKS[name]

    def smooth(x):
        """Go smoothly from 0 to 1."""
        x = np.clip(x, 0, 1)
        return x * x * (3 - 2 * x)

    part = np.linspace(0, 1, 4001)                      # how far along the arc, from 0 to 1
    angle = math.radians(HALF_ANGLE) * (2 * part - 1)
    size = smooth(part / FADE) * smooth((1 - part) / FADE)
    distance = RADIUS + side * size * np.sin(2 * math.pi * side_waves * part + side_start)
    height = TABLE_Z + HEIGHT + up * size * np.sin(2 * math.pi * up_waves * part + up_start)
    points = np.c_[distance * np.cos(angle), distance * np.sin(angle), height]

    # Space the points evenly along the track.
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    along = np.linspace(0, length[-1], count)
    line = np.c_[[np.interp(along, length, points[:, k]) for k in range(3)]].T
    heading = np.gradient(line, along, axis=0)
    return line, heading / np.linalg.norm(heading, axis=1, keepdims=True), along


def show_plan(name: str) -> np.ndarray:
    """Find the joint angles that carry the ring along one of the five tracks, and check them.

    make_tracks.follow does the same for the practice tracks, but in 41 steps, and it wants more room for the ring. The bends
    of Extra hard and Brutal turn the arm too quickly for that.

    Args:
        name: Which track: a name from TRACKS.

    Returns:
        One row of six joint angles for each of 41 places along the track.

    Raises:
        ValueError: If the arm cannot follow the track safely.
    """
    line, heading, along = show_line(name, 401)
    design = make_plan()                                                    # good first guesses, from the design track
    flanges = [part_poses(q)[-1] for q in design]
    rings = np.array([f[:3, 3] + STICK * f[:3, 2] for f in flanges])
    way_round = 1.0 if flanges[len(design) // 2][1, 0] > 0 else -1.0        # which way round the ring goes on the track

    stops = np.linspace(END_MARGIN, along[-1] - END_MARGIN, STOPS)
    where = np.c_[[np.interp(stops, along, line[:, k]) for k in range(3)]].T
    way = np.c_[[np.interp(stops, along, heading[:, k]) for k in range(3)]].T
    way /= np.linalg.norm(way, axis=1, keepdims=True)

    plan = np.zeros((STOPS, 6))
    middle = STOPS // 2
    first = design[np.linalg.norm(rings - where[middle], axis=1).argmin()]
    for order in (range(middle, STOPS), range(middle - 1, -1, -1)):         # from the middle out to each end
        guess = first if order[0] == middle else plan[middle]
        for i in order:
            plan[i], off = solve_pose(where[i], way_round * way[i], guess)
            if off > 1e-4 or (i != middle and np.abs(plan[i] - guess).max() > BIGGEST_TURN):
                raise ValueError(f"the arm cannot follow the track {name}: it cannot reach place {i} of {STOPS} smoothly")
            guess = plan[i]
    if np.minimum(plan - LIMITS[:, 0], LIMITS[:, 1] - plan).min() < LIMIT_MARGIN:
        raise ValueError(f"the track {name} takes a joint too close to its limit")
    if min(ring_gap(part_poses(q)[-1], line, ring_points(RING_R)) for q in plan) < SMALLEST_GAP:
        raise ValueError(f"the ring has too little space on the track {name}")
    if arm_hits(plan[::10], line):
        raise ValueError(f"the arm would hit something on the track {name}")
    return plan[::3]


def main() -> None:
    """Print the facts of each track, and check that the arm can follow it."""
    for name in TRACKS:
        line, heading, along = show_line(name, 401)
        bend = np.linalg.norm(np.gradient(heading, along, axis=0)[4:-4], axis=1).max()
        steepest = math.degrees(math.asin(np.abs(heading[:, 2]).max()))
        show_plan(name)
        print(f"{name:11s} {along[-1] * 1000:4.0f} mm long, steepest part {steepest:2.0f} degrees, tightest bend "
              f"{1000 / bend:4.0f} mm: the arm can follow it")


if __name__ == "__main__":
    main()
