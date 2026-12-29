"""Check the printed parts of the buzz wire game against the arm, before printing them.

What this program does
    1. Loads the files that will be printed: the stand's two legs, the new bottom half, the five rods and the ring.
    2. Puts them together around the 3D model of the arm, where they belong.
    3. Checks that the ends of every rod fit in the posts.
    4. Moves the arm along every track, and between upright and the track, and measures the smallest space between the ring or
       the arm and the printed parts.

Why
    The simulation uses simple shapes: its posts are thin rods. The real posts are wider, because a rod has to be held by
    something. This check uses the real shapes.

How to run it (PowerShell, from the project's main folder). It takes about a minute and moves nothing.
    C:/dev/IsaacLab/.venv/Scripts/python.exe cad/track/check_stand.py

What it cannot tell you
    Whether the prints are strong enough or come out at the right size, and how far the real arm is from its model.

Units
    Millimetres.
"""
import math
import xml.etree.ElementTree as ET
from multiprocessing import Pool

import numpy as np
import trimesh
from build_rods import BLOCK_FRONT, SIDES, TAPER, build_rod
from scipy.spatial import cKDTree

from arm_model import MODEL, MOUNT_H, REPO, frame, part_poses  # build_rods.py has added the folder sim
from buzz_track import STICK
from show_tracks import TRACKS, show_plan

RING_FROM_PLATE = 78.3      # from the outside of the arm's end plate to the middle of the ring (ring_c in ring-and-stick.sc)
ENOUGH = 5.0                # the ring must stay at least this far from the stand. The arm's worst error so far was 3.6 mm (EXP-023)
RING_DOTS, ARM_DOTS = 1.0, 3.0          # distance between the dots that describe the ring and stand, and the arm


def load(name: str) -> trimesh.Trimesh:
    """Load a printed part of the stand, and turn it from the drawing's directions to the arm's directions."""
    mesh = trimesh.load(REPO / "cad" / name)
    mesh.apply_transform(np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, -MOUNT_H * 1000], [0, 0, 0, 1.0]]))
    return mesh


def dots(mesh: trimesh.Trimesh, apart: float) -> np.ndarray:
    """Cover the surface of a part with dots.

    Args:
        mesh: The part.
        apart: About how far the dots are from each other.
    """
    return trimesh.sample.sample_surface(mesh, max(200, round(mesh.area / apart**2)), seed=1)[0]


def arm_dots() -> list[np.ndarray]:
    """Cover every part of the arm with dots, each part seen from its own joint."""
    parts = []
    for link in ET.parse(MODEL / "mycobot_280_m5.urdf").getroot().findall("link"):
        look = link.find("visual")
        mesh = trimesh.load(MODEL / look.find("geometry/mesh").get("filename"))
        mesh.apply_transform(frame(look))
        mesh.apply_scale(1000)
        parts.append(dots(mesh, ARM_DOTS))
    return parts


def least_space(poses, ring: np.ndarray, arm: list[np.ndarray], around: dict[str, cKDTree]) -> dict[str, float]:
    """Move the arm through some poses and find the smallest space to each thing around it.

    Args:
        poses: Rows of six joint angles.
        ring: The dots of the ring and its stick, seen from the end plate.
        arm: The dots of the arm's parts.
        around: The things around the arm, by name.

    Returns:
        The smallest distance of the ring, and of the arm, to each thing.
    """
    least = {}
    for pose in poses:
        placed = [(part[:3, :3], part[:3, 3] * 1000) for part in part_poses(pose)]
        moved = {"ring": ring @ placed[-1][0].T + placed[-1][1],
                 "arm": np.vstack([p @ turn.T + place for p, (turn, place) in list(zip(arm, placed))[2:]])}
        for who, points in moved.items():
            for what, tree in around.items():
                space = float(tree.query(points)[0].min())
                least[f"{who} to {what}"] = min(space, least.get(f"{who} to {what}", math.inf))
    return least


def check(name: str) -> tuple[str, bool]:
    """Check one track.

    Args:
        name: Which track.

    Returns:
        A line of text with the results, and whether everything is all right.
    """
    legs = [load("track/leg-left.stl"), load("track/leg-right.stl")]
    rod, line, places = build_rod(name)

    # The ends of the rod: no point may be inside a post.
    from_end = np.minimum(places - places[0], places[-1] - places)
    near = np.repeat(from_end < -places[0] + BLOCK_FRONT + TAPER, SIDES)
    ends = rod.vertices[:SIDES * len(line)][near]
    clash = sum(int(leg.contains(ends).sum()) for leg in legs)

    ring_mesh = trimesh.load(REPO / "cad/ring/ring-40mm.stl")
    ring_mesh.apply_translation([0, 0, STICK * 1000 - RING_FROM_PLATE])
    ring, arm = dots(ring_mesh, RING_DOTS), arm_dots()
    stand = {"stand": cKDTree(np.vstack([dots(leg, RING_DOTS) for leg in legs])),
             "base": cKDTree(dots(load("track/bottom-half-with-slots.stl"), ARM_DOTS))}
    plan = show_plan(name)
    on_track = least_space(plan, ring, arm, stand | {"rod": cKDTree(dots(rod, RING_DOTS / 2))})
    way = [plan[i] * share for i in (0, 20, 40) for share in np.linspace(0, 1, 16)]         # upright is 0 for every joint
    to_track = least_space(way, ring, arm, stand)

    ring_space = min(on_track["ring to stand"], to_track["ring to stand"])
    others = min(v for k, v in (on_track | to_track).items() if k.startswith("arm") or k == "ring to base")
    good = clash == 0 and ring_space > ENOUGH and others > ENOUGH
    return (f"{name:11s} rod ends {'fit' if clash == 0 else 'DO NOT FIT'}, smallest space: ring to rod {on_track['ring to rod']:4.1f} mm, "
            f"ring to stand {ring_space:4.1f} mm, everything else {others:4.1f} mm   {'ok' if good else 'NOT OK'}", good)


def main() -> None:
    """Check all five tracks at the same time, and say whether the parts can be printed."""
    with Pool(len(TRACKS)) as pool:
        results = pool.map(check, TRACKS)
    for text, _ in results:
        print(text)
    print("Everything fits." if all(good for _, good in results) else "Do not print these parts yet.")


if __name__ == "__main__":
    main()
