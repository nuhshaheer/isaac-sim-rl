"""Make the five printed rods of the buzz wire game, from the same numbers that the policy uses.

What this program does
    1. Reads the shape of each track from sim/show_tracks.py.
    2. Builds a rod that follows it, with a square block at each end that drops into the posts of the stand.
    3. Checks the finished rod: it is one closed body, its middle is on the track, and it fits on the printer's bed.
    4. Saves one .stl file per track in this folder, and the first part of the Easy rod as a small test piece. Older files with
       the same names are replaced.

Why
    The policy cannot see the track. If the printed rod had another shape than the numbers, the ring would hit it. So the
    rods are calculated, not drawn by hand. Never edit an .stl file: change the numbers and run this program again.

How to run it (PowerShell, from the project's main folder). It takes a few seconds and moves nothing.
    C:/dev/IsaacLab/.venv/Scripts/python.exe cad/track/build_rods.py

What the rod looks like
    Cut through, the rod is round with a small flat underneath. The end blocks are level with that flat, so the Easy rod lies
    flat on the printer's bed. The rod is printed 5.8 mm thick, because copper tape brings it to about 6 mm.

Units
    Millimetres, because printers use them. The track itself comes in metres.
"""
import math
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "sim"))
from show_tracks import TRACKS, show_line  # noqa: E402  (the folder has to be added first)

ROD_R = 2.9                 # half the rod's thickness before the tape goes on
FLAT = 2.2                  # the flat underneath is this far below the middle of the rod
BLOCK_W = 8.0               # the end block: width
BLOCK_H = 7.0               # and height, measured from the flat
BLOCK_BACK = 8.0            # the block starts this far behind the middle of the post
BLOCK_FRONT = 6.0           # and ends this far in front of it
TAPER = 4.0                 # over this length the block changes into the round rod
STRAIGHT = 20.0             # the rod leaves the post straight, and is exactly on the track from here on
TEST_PIECE = 30.0           # length of the test piece, from the middle of the post
BED = 256.0                 # the printer's bed is this wide and deep (Bambu Lab P1S)
STEP = 1.5                  # distance between two cuts through the rod
SIDES = 48                  # points around each cut


def cut_shapes() -> tuple[np.ndarray, np.ndarray]:
    """Draw the two shapes of a cut through the rod: the block, and the round rod with its flat.

    Returns:
        Two lists of points (to the side, up), in the same order around the middle, so that one can change into the other.
    """
    turn = np.linspace(0, 2 * math.pi, SIDES, endpoint=False)
    way = np.c_[np.cos(turn), np.sin(turn)]
    with np.errstate(divide="ignore"):
        to_side = BLOCK_W / 2 / np.abs(way[:, 0])
        to_top = np.where(way[:, 1] > 0, BLOCK_H - FLAT, FLAT) / np.abs(way[:, 1])
        to_flat = np.where(way[:, 1] < 0, FLAT / np.abs(way[:, 1]), np.inf)
    block = way * np.minimum(to_side, to_top)[:, None]
    for corner in ((1, 1), (-1, 1), (-1, -1), (1, -1)):             # move the nearest point onto each corner
        point = np.array([corner[0] * BLOCK_W / 2, BLOCK_H - FLAT if corner[1] > 0 else -FLAT])
        block[np.argmax(way @ (point / np.linalg.norm(point)))] = point
    rod = way * np.minimum(ROD_R, to_flat)[:, None]
    return block, rod


def middle_line(name: str) -> tuple[np.ndarray, np.ndarray]:
    """Calculate the line through the middle of a rod, with the straight pieces for the blocks at both ends.

    Args:
        name: Which track: a name from TRACKS in show_tracks.py.

    Returns:
        The points of the line, and how far along the track each point is. The blocks reach past 0 and past the end.
    """
    track, _, along = show_line(name, 2001)
    track, along = track * 1000, along * 1000
    end = along[-1]
    places = np.r_[-BLOCK_BACK, np.arange(0, BLOCK_FRONT, 2.0), BLOCK_FRONT, BLOCK_FRONT + TAPER]
    inside = np.linspace(BLOCK_FRONT + TAPER, end - BLOCK_FRONT - TAPER, round((end - 2 * (BLOCK_FRONT + TAPER)) / STEP))
    places = np.r_[places, inside[1:-1], end - places[::-1]]

    line = np.c_[[np.interp(places, along, track[:, k]) for k in range(3)]].T
    for post, sign in ((track[0], 1.0), (track[-1], -1.0)):         # keep both ends straight, level and square to the arc
        ahead = np.array([-post[1], post[0], 0.0]) / math.hypot(post[0], post[1])     # along the arc, to the arm's left
        from_post = places if sign > 0 else end - places
        x = np.clip((from_post - BLOCK_FRONT) / (STRAIGHT - BLOCK_FRONT), 0, 1)
        blend = (x * x * (3 - 2 * x))[:, None]                      # 0 in the block, 1 from STRAIGHT on
        line = blend * line + (1 - blend) * (post + sign * from_post[:, None] * ahead)
    return line, places


def build_rod(name: str, length: float = math.inf) -> tuple[trimesh.Trimesh, np.ndarray, np.ndarray]:
    """Build one rod in the place where it hangs between the posts.

    Args:
        name: Which track.
        length: Stop this far along the track. The whole rod, unless a length is given.

    Returns:
        The rod, the line through its middle, and how far along the track each point of the line is.
    """
    line, places = middle_line(name)
    block, rod = cut_shapes()
    end = places[-1] - BLOCK_BACK
    from_post = np.minimum(places, end - places)
    share = np.clip((from_post - BLOCK_FRONT) / TAPER, 0, 1)        # 0 is the block, 1 is the round rod

    ahead = np.gradient(line, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1, keepdims=True)
    side = np.cross(ahead, [0.0, 0.0, 1.0])                         # stays level, so the rod never twists
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, ahead)

    points = []
    for p, s, u, k in zip(line, side, up, share):
        shape = (1 - k) * block + k * rod
        points.append(p + shape[:, :1] * s + shape[:, 1:] * u)
    keep = places <= length
    points, line, places = points[:keep.sum()], line[keep], places[keep]
    count = len(points)
    points = np.vstack([*points, line[0], line[-1]])                # the last two close the ends

    now = np.arange(SIDES)
    after = (now + 1) % SIDES
    faces = []
    for i in range(count - 1):
        a, b = i * SIDES, (i + 1) * SIDES
        faces += [np.c_[a + now, a + after, b + after], np.c_[a + now, b + after, b + now]]
    last = (count - 1) * SIDES
    faces.append(np.c_[np.full(SIDES, count * SIDES), after, now])
    faces.append(np.c_[np.full(SIDES, count * SIDES + 1), last + now, last + after])
    mesh = trimesh.Trimesh(points, np.vstack(faces), process=False)
    if mesh.volume < 0:
        mesh.invert()
    return mesh, line, places


def lay_on_bed(mesh: trimesh.Trimesh) -> tuple[trimesh.Trimesh, float]:
    """Turn a rod flat round so that it takes the least room, and put it on the bed.

    Args:
        mesh: The rod, in the place where it hangs.

    Returns:
        The rod ready to print, and the width of the smallest square that it fits in.
    """
    best = (math.inf, 0.0)
    for angle in np.radians(np.arange(0, 180)):
        turned = mesh.vertices[:, :2] @ np.array([[math.cos(angle), math.sin(angle)], [-math.sin(angle), math.cos(angle)]])
        best = min(best, (float(np.ptp(turned, axis=0).max()), angle))
    laid = mesh.copy()
    laid.apply_transform(trimesh.transformations.rotation_matrix(best[1], [0, 0, 1]))
    laid.apply_translation(-np.r_[laid.bounds.mean(axis=0)[:2], laid.bounds[0, 2]])
    return laid, best[0]


def check_rod(name: str, mesh: trimesh.Trimesh, line: np.ndarray, places: np.ndarray, size: float) -> None:
    """Stop with an error if a rod is not right.

    Args:
        name: Which track.
        mesh: The rod.
        line: The line through its middle.
        places: How far along the track each point of the line is.
        size: The square that the rod needs on the bed.

    Raises:
        ValueError: If a check fails.
    """
    if not mesh.is_watertight or not mesh.is_winding_consistent:
        raise ValueError(f"{name}: the rod is not one closed body")
    if size > BED - 10:
        raise ValueError(f"{name}: the rod needs {size:.0f} mm and does not fit on the bed")
    track = show_line(name, 4001)[0] * 1000
    end = places[-1] - BLOCK_BACK
    played = (places > STRAIGHT) & (places < end - STRAIGHT)        # the ring stays 35 mm from the posts
    off = max(np.linalg.norm(track - p, axis=1).min() for p in line[played])
    if off > 0.1:
        raise ValueError(f"{name}: the rod is up to {off:.2f} mm off the track")
    surface = mesh.vertices[:SIDES * len(line)].reshape(len(line), SIDES, 3)[played]
    thick = np.linalg.norm(surface - line[played][:, None], axis=2)
    if thick.max() > ROD_R + 0.001 or thick.min() < FLAT - 0.001:
        raise ValueError(f"{name}: the rod is {thick.min():.2f} to {thick.max():.2f} mm from its middle to its surface")


def main() -> None:
    """Build, check and save all five rods."""
    for name in TRACKS:
        mesh, line, places = build_rod(name)
        laid, size = lay_on_bed(mesh)
        check_rod(name, mesh, line, places, size)
        file = HERE / f"rod-{name}.stl"
        laid.export(file)
        print(f"{file.name:20s} {places[-1] - BLOCK_BACK:4.0f} mm along the rod from post to post, "
              f"{np.ptp(laid.vertices[:, 2]):3.0f} mm high, needs {size:3.0f} x {size:3.0f} mm of the bed, "
              f"{mesh.volume / 1000:4.1f} cm3")
    lay_on_bed(build_rod("easy", TEST_PIECE)[0])[0].export(HERE / "fit-test-rod-end.stl")
    print("fit-test-rod-end.stl  the first part of the Easy rod, to try in the post")


if __name__ == "__main__":
    main()
