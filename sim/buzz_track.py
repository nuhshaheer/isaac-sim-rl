"""Buzz wire game: the shape of the track and ring, and a check that the arm can play it.

What this program does
    1. Defines the game's design: a wavy track, curved around the front of the arm, and a ring on a stick.
    2. Works out the joint angles the arm needs to carry the ring along the whole track.
    3. Reports how close the ring and the arm come to touching anything, without needing the simulator.

Why
    A design that the arm cannot follow is a waste of printing time. Changing a number here is free.
    follow_track_test.py then plays the same design in the simulator, with real physics.

How to run it (PowerShell, from the project's main folder). It takes well under a minute.
    C:/dev/IsaacLab/.venv/Scripts/python.exe sim/buzz_track.py

Words used below
    Gap       The empty space between the ring's metal and the track's surface. At 0 they touch and the buzzer sounds.
    Centred   The track passes through the middle of the ring. This gives the largest gap.
    Plan      The list of joint angles that carries the ring from one end of the track to the other.

Units and directions
    Metres and radians, as in arm_model.py. x points forward from the arm, y to its left, z up.
"""
import math

import numpy as np
import trimesh
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from trimesh.transformations import rotation_matrix

from arm_model import LIMITS, MOUNT_H, overlap, part_poses, place

# ----------------------------------------------------------------------------------------------------------------------
# The design. These are starting values: change them here, then run this file again.
# ----------------------------------------------------------------------------------------------------------------------
RADIUS = 0.200              # the track's average distance from the arm's centre (at 0.220 the outer bends were out of reach)
HALF_ANGLE = 45.0           # how far the track reaches to each side of straight ahead, in degrees
HEIGHT = 0.110              # the track's average height above the table
SIDE_WAVE = (0.020, 2.0)    # waves towards and away from the arm: size each way, and how many waves
UP_WAVE = (0.015, 2.0)      # waves up and down: size each way, and how many waves
TRACK_R = 0.003             # the track is a rod 6 mm thick
POST_R = 0.005              # the posts are rods 10 mm thick

STICK = 0.080               # from the flange to the middle of the ring
RING_INNER_R = 0.025        # the hole in the ring is 50 mm wide (less if you choose so: ring_task/track_parts.py)
RING_WIRE_R = 0.002         # the ring is made of rod 4 mm thick
STICK_R = 0.004             # the stick is 8 mm thick

END_MARGIN = 0.035          # the ring starts and stops this far from the ends, to stay clear of the posts
POINTS = 101                # how many places along the track the plan covers

ARM_ERROR_DEG = 0.9         # the largest joint error seen on the real arm B (docs, 2026-12-16 and 2026-12-26)

TABLE_Z = -MOUNT_H                          # height of the table's surface, seen from the arm


# ----------------------------------------------------------------------------------------------------------------------
# The track and the ring
# ----------------------------------------------------------------------------------------------------------------------
def track_line(count: int = 401, radius: float = RADIUS, half_angle: float = HALF_ANGLE, height: float = HEIGHT,
               side_wave=(*SIDE_WAVE, 0.0), up_wave=(*UP_WAVE, math.pi / 2)) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Calculate the curve that runs through the middle of a track.

    It is an arc around the arm with two smooth waves added: one towards and away from the arm, one up and down.
    Without any settings it gives the design above. make_tracks.py passes other settings to get other tracks.

    Args:
        count: How many points to describe the curve with.
        radius: Average distance from the arm's centre.
        half_angle: How far the track reaches to each side of straight ahead, in degrees.
        height: Average height above the table.
        side_wave: Waves towards and away from the arm: size each way, how many, and where in the wave the track starts.
        up_wave: The same three numbers for the waves up and down.

    Returns:
        Three lists with one entry per point: its position, the direction the track is heading there, and its distance
        along the track from the start. The start is on the arm's right.
    """
    t = np.linspace(0, 1, 4001)
    angle = np.radians(half_angle) * (2 * t - 1)
    r = radius + side_wave[0] * np.sin(2 * math.pi * side_wave[1] * t + side_wave[2])
    z = TABLE_Z + height + up_wave[0] * np.sin(2 * math.pi * up_wave[1] * t + up_wave[2])
    points = np.c_[r * np.cos(angle), r * np.sin(angle), z]
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    # Space the points evenly along the track.
    along = np.linspace(0, length[-1], count)
    line = np.c_[[np.interp(along, length, points[:, k]) for k in range(3)]].T
    heading = np.gradient(line, along, axis=0)
    return line, heading / np.linalg.norm(heading, axis=1, keepdims=True), along


def tube(line: np.ndarray, radius: float, sides: int = 12) -> trimesh.Trimesh:
    """Make a round rod that follows a curve.

    Args:
        line: The points of the curve.
        radius: Half the rod's thickness.
        sides: How many flat faces approximate the round shape.
    """
    pieces = []
    for a, b in zip(line[:-1], line[1:]):
        pieces.append(trimesh.creation.cylinder(radius=radius, segment=(a, b), sections=sides))
    return trimesh.util.concatenate(pieces)


def track_mesh() -> trimesh.Trimesh:
    """Build the track's 3D shape together with its two posts, which stand on the table."""
    line = track_line(121)[0]
    posts = [trimesh.creation.cylinder(radius=POST_R, segment=([*p[:2], TABLE_Z], p), sections=20)
             for p in (line[0], line[-1])]
    return trimesh.util.concatenate([tube(line, TRACK_R), *posts])


def ring_mesh(inner_r: float = RING_INNER_R) -> trimesh.Trimesh:
    """Build the ring and its stick, as seen from the flange: the stick points along the flange's z direction.

    The middle of the ring always stays STICK away from the flange, so a smaller ring hangs on a longer stick.

    Args:
        inner_r: Half the width of the hole.
    """
    ring_r = inner_r + RING_WIRE_R          # from the ring's middle to the middle of its metal
    ring = trimesh.creation.torus(major_radius=ring_r, minor_radius=RING_WIRE_R, major_sections=64, minor_sections=12)
    ring.apply_transform(rotation_matrix(math.pi / 2, [0, 1, 0]))      # stand it up, so that the track passes along x
    ring.apply_translation([0, 0, STICK])
    stick = trimesh.creation.cylinder(radius=STICK_R, segment=([0, 0, 0], [0, 0, STICK - ring_r]), sections=20)
    return trimesh.util.concatenate([ring, stick])


def ring_points(inner_r: float = RING_INNER_R) -> np.ndarray:
    """Describe the ring's wire as 72 points around the hole, as seen from the flange.

    Args:
        inner_r: Half the width of the hole.
    """
    turn = np.linspace(0, 2 * math.pi, 73)[:-1]
    ring_r = inner_r + RING_WIRE_R
    return np.c_[np.zeros(72), ring_r * np.cos(turn), STICK + ring_r * np.sin(turn)]


RING_POINTS = ring_points()
TRACK_POINTS = track_line()[0]


def ring_gap(flange: np.ndarray, line: np.ndarray = TRACK_POINTS, points: np.ndarray = RING_POINTS) -> float:
    """Measure the space left between the ring's metal and the track.

    Args:
        flange: The pose of the flange.
        line: The points of the track. The design above, unless another track is given.
        points: The points of the ring, from ring_points(). The design above, unless another ring is given.

    Returns:
        The gap in metres. Zero or less means they touch.
    """
    ring = points @ flange[:3, :3].T + flange[:3, 3]
    distance = np.linalg.norm(ring[:, None] - line[None], axis=2).min()
    return float(distance) - RING_WIRE_R - TRACK_R


# ----------------------------------------------------------------------------------------------------------------------
# The plan: joint angles that carry the ring along the track
# ----------------------------------------------------------------------------------------------------------------------
def solve_pose(point, heading, guess) -> tuple[np.ndarray, float]:
    """Find joint angles that centre the ring on one point of the track, square to it, with the stick on top.

    This is called inverse kinematics. The computer starts from a guess and keeps improving it.

    Args:
        point: Where the middle of the ring should be.
        heading: The direction in which the track should pass through the ring.
        guess: Joint angles to start searching from.

    Returns:
        The joint angles, and how far off they still are (0 is perfect).
    """
    down = np.array([0.0, 0.0, -1.0])
    down -= (down @ heading) * heading          # lean the stick with the track's slope, so the ring stays square to it
    down /= np.linalg.norm(down)

    def miss(q):
        flange = part_poses(q)[-1]
        return np.r_[(flange[:3, 3] + STICK * flange[:3, 2] - point) * 20, flange[:3, 0] - heading, flange[:3, 2] - down]

    result = least_squares(miss, guess, bounds=(LIMITS[:, 0], LIMITS[:, 1]), max_nfev=80)
    return result.x, float(np.abs(result.fun).max())


def make_plan() -> np.ndarray:
    """Find a smooth set of joint angles for the whole track.

    An arm can usually reach the same spot in several ways, for example with its elbow up or down. This tries many
    starting guesses in the middle of the track and extends each one to both ends. It keeps the one that stays furthest
    from the joints' limits, among those that never jump and keep the arm clear of the track, the table and itself.

    Returns:
        One row of six joint angles for each of the POINTS places along the track.

    Raises:
        RuntimeError: If no such plan exists for this design.
    """
    line, heading, along = track_line()
    stops = np.linspace(END_MARGIN, along[-1] - END_MARGIN, POINTS)
    where = np.c_[[np.interp(stops, along, line[:, k]) for k in range(3)]].T
    way = np.c_[[np.interp(stops, along, heading[:, k]) for k in range(3)]].T
    way /= np.linalg.norm(way, axis=1, keepdims=True)

    rng = np.random.default_rng(0)
    middle = POINTS // 2
    starts = []
    for sign in (1, -1):                        # the ring can go onto the track either way round
        for _ in range(40):
            q, off = solve_pose(where[middle], sign * way[middle], rng.uniform(LIMITS[:, 0], LIMITS[:, 1]) * 0.9)
            if off < 1e-4 and not any(s == sign and np.abs(q - p).max() < 0.05 for s, p in starts):
                starts.append((sign, q))

    best, best_margin = None, 0.0
    for sign, q_middle in starts:
        plan = np.zeros((POINTS, 6))
        plan[middle] = q_middle
        good = True
        for order in (range(middle + 1, POINTS), range(middle - 1, -1, -1)):
            q = q_middle
            for i in order:
                new, off = solve_pose(where[i], sign * way[i], q)
                if off > 1e-4 or np.abs(new - q).max() > 0.2:       # cannot reach, or a sudden jump
                    good = False
                    break
                plan[i] = q = new
            if not good:
                break
        if not good:
            continue
        margin = np.minimum(plan - LIMITS[:, 0], LIMITS[:, 1] - plan).min()
        if margin > best_margin and not arm_hits(plan[::10]):
            best, best_margin = plan, margin
    if best is None:
        raise RuntimeError("The arm cannot follow this track. Change the design at the top of buzz_track.py.")
    return best


# ----------------------------------------------------------------------------------------------------------------------
# Safety checks
# ----------------------------------------------------------------------------------------------------------------------
def obstacles(line: np.ndarray = TRACK_POINTS) -> np.ndarray:
    """Return points along a track and both of its posts, which the arm itself must not touch.

    Args:
        line: The points of the track. The design above, unless another track is given.
    """
    ends = line[[0, -1]]
    posts = [np.linspace([*p[:2], TABLE_Z], p, 30) for p in ends]
    return np.concatenate([line[::4], *posts])


def arm_space(q, line: np.ndarray = TRACK_POINTS) -> float:
    """Measure the space between the arm and the track or posts. The ring and its stick are not included.

    Args:
        q: The six joint angles.
        line: The points of the track. The design above, unless another track is given.

    Returns:
        The space in metres. It is a careful estimate: the real space is at least this large.
    """
    points = obstacles(line)
    space = np.inf
    for hull in place(q):
        sides = ConvexHull(hull).equations                                  # the flat faces of the shrink-wrapped part
        outside = (points @ sides[:, :3].T + sides[:, 3]).max(axis=1)       # how far each point is beyond them
        space = min(space, outside.min())
    return float(space) - POST_R


def arm_hits(plan, line: np.ndarray = TRACK_POINTS) -> bool:
    """Check whether the arm touches the track, a post, the table or base, or itself, anywhere in a plan.

    Args:
        plan: The joint angles to check, one row per pose.
        line: The points of the track. The design above, unless another track is given.
    """
    for q in plan:
        parts = place(q)
        if arm_space(q, line) < 0.005 or min(p[:, 2].min() for p in parts[2:]) < 0.005:
            return True
        if any(overlap(parts[a], parts[b]) for a in range(7) for b in range(a + 2, 7)):
            return True
    return False


def main() -> None:
    """Check the design and print a report."""
    line, heading, along = track_line()
    slope = np.degrees(np.arcsin(np.abs(heading[:, 2]))).max()
    print(f"Track: {along[-1] * 1000:.0f} mm long, steepest slope {slope:.0f} degrees, "
          f"{(line[:, 2].min() - TABLE_Z) * 1000:.0f} to {(line[:, 2].max() - TABLE_Z) * 1000:.0f} mm above the table")

    plan = make_plan()
    travel = np.degrees(np.abs(np.diff(plan, axis=0)).sum(axis=0))
    margin = np.degrees(np.minimum(plan - LIMITS[:, 0], LIMITS[:, 1] - plan).min(axis=0))
    print("\nThe arm can follow the whole track.")
    print("  joint   lowest  highest   total turning   distance from its limit   (degrees)")
    for j in range(6):
        low, high = np.degrees(plan[:, j].min()), np.degrees(plan[:, j].max())
        print(f"    {j + 1}    {low:7.1f}  {high:7.1f}   {travel[j]:9.1f}   {margin[j]:16.1f}")

    flanges = [part_poses(q)[-1] for q in plan]
    gaps = [ring_gap(f) * 1000 for f in flanges]
    posts = obstacles()[len(TRACK_POINTS[::4]):]
    post_gap = min(np.linalg.norm((RING_POINTS @ f[:3, :3].T + f[:3, 3])[:, None] - posts[None], axis=2).min()
                   for f in flanges) - RING_WIRE_R - POST_R
    print(f"\nRing to track, when centred:   {min(gaps):5.1f} mm at the tightest spot")
    print(f"Ring to posts:                 {post_gap * 1000:5.1f} mm at the closest")
    print(f"Arm to track and posts:        {min(arm_space(q) for q in plan) * 1000:5.1f} mm at the closest")
    print(f"Lowest moving arm part:        {(min(p[:, 2].min() for q in plan for p in place(q)[2:]) - TABLE_Z) * 1000:5.1f}"
          " mm above the table")

    # Pretend to be the real arm: add a random error to every joint, many times, and see how much gap is left.
    rng = np.random.default_rng(1)
    error = np.radians(ARM_ERROR_DEG)
    shaky = np.array([ring_gap(part_poses(q + rng.uniform(-error, error, 6))[-1]) for q in np.repeat(plan[::4], 100, 0)])
    print(f"\nWith random joint errors of up to {ARM_ERROR_DEG} degrees, like the real arm's ({len(shaky)} tries):")
    print(f"  smallest gap {shaky.min() * 1000:.1f} mm, touches {int((shaky <= 0).sum())}")


if __name__ == "__main__":
    main()
