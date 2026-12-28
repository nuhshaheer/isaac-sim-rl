"""Shared facts about the arm and its surroundings: sizes, shapes, and where each part is for given joint angles.

What this file does
    It holds everything the other programs in this folder need to know about the real setup, so that every measurement is
    written down in one place only. It is not run by itself; the other programs import it.

Words used below
    Pose    Where something is and which way it is turned, stored together in one 4 x 4 grid of numbers (a matrix).
    Hull    A part's shape as if it were shrink-wrapped. It is slightly bigger than the real part.
    Flange  The round plate at the end of the arm, where the ring holder is attached.

Units and directions
    Metres and radians. x points forward from the arm (across the table's short side), y to its left, z up.
    The point (0, 0, 0) is the centre of the arm's underside, which is also the top of the base.
"""
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import trimesh
from scipy.optimize import linprog
from trimesh.transformations import euler_matrix, rotation_matrix

REPO = Path(__file__).resolve().parents[1]      # the project's main folder
MODEL = REPO / "assets/mycobot_280_m5"          # the robot description and its 3D shapes

MOUNT_H = 0.032                     # height of the printed base (cad/README.md)
TABLE = (0.381, 0.762, 0.0182)      # table depth (x), width (y) and thickness
EDGE_TO_ARM = 0.055                 # clamped table edge to the arm's centre (calculated, not measured)


def mount_mesh() -> trimesh.Trimesh:
    """Build the shape of the printed base from the same file that was sent to the 3D printer.

    The base is two identical printed halves. This loads one half, copies it, turns the copy over and stacks the two,
    just as the real one was put together.

    Returns:
        The whole base as one 3D shape, with its top surface at height 0.
    """
    half = trimesh.load(REPO / "cad/mount/base-half_print-2x.stl")
    half.apply_scale(0.001)                                             # millimetres to metres
    upper = half.copy()
    upper.apply_transform(rotation_matrix(math.pi, [0, 1, 0]))          # turn it upside down
    half.apply_translation([0, 0, -MOUNT_H])                            # move the other half to the bottom
    mesh = trimesh.util.concatenate([half, upper])
    mesh.apply_transform(rotation_matrix(math.pi / 2, [0, 0, 1]))       # long side along the clamped table edge
    return mesh


def frame(el) -> np.ndarray:
    """Read where a part sits relative to the part before it.

    Args:
        el: A joint or a shape from the robot file.

    Returns:
        Its pose.
    """
    o = el.find("origin")
    m = euler_matrix(*map(float, o.get("rpy").split()), "sxyz")
    m[:3, 3] = [float(v) for v in o.get("xyz").split()]
    return m


def _load_hulls(root) -> list[np.ndarray]:
    """Load each part's hull as a cloud of points, thinned out to keep the sums fast (the shape barely changes)."""
    directions = trimesh.creation.icosphere(subdivisions=3).vertices
    hulls = []
    for link in root.findall("link"):
        collision = link.find("collision")
        mesh = trimesh.load(MODEL / collision.find("geometry/mesh").get("filename"))
        mesh.apply_transform(frame(collision))
        points = mesh.vertices
        hulls.append(points[np.unique(np.argmax(points @ directions.T, axis=0))])
    return hulls


_root = ET.parse(MODEL / "mycobot_280_m5.urdf").getroot()
PARTS = [link.get("name") for link in _root.findall("link")]            # base_link, link1 ... link5, flange
HULLS = _load_hulls(_root)
JOINT_FRAMES = [frame(j) for j in _root.findall("joint")]
# Lowest and highest angle of each joint.
LIMITS = np.array([[float(j.find("limit").get(k)) for k in ("lower", "upper")] for j in _root.findall("joint")])


def part_poses(q) -> list[np.ndarray]:
    """Work out where every part of the arm is.

    It starts at the base and works along the arm. Each joint turns everything that comes after it.

    Args:
        q: The six joint angles.

    Returns:
        The pose of each part, from the base to the flange.
    """
    poses = [np.eye(4)]
    for joint_frame, angle in zip(JOINT_FRAMES, q):
        turn = np.eye(4)
        c, s = math.cos(angle), math.sin(angle)
        turn[:2, :2] = [[c, -s], [s, c]]
        poses.append(poses[-1] @ joint_frame @ turn)
    return poses


def place(q) -> list[np.ndarray]:
    """Return the points of each part's hull for a given pose of the arm, from the base to the flange.

    Args:
        q: The six joint angles.
    """
    return [hull @ pose[:3, :3].T + pose[:3, 3] for hull, pose in zip(HULLS, part_poses(q))]


def overlap(a, b) -> bool:
    """Check whether two parts overlap.

    If a flat sheet of glass could be slid between two shrink-wrapped parts, they do not touch. This searches for such
    a sheet. If none exists, the parts overlap.

    Args:
        a: The points of the first part.
        b: The points of the second part.

    Returns:
        True if the parts overlap.
    """
    # Quick test first: parts whose surrounding boxes are apart cannot touch.
    if (a.max(0) < b.min(0)).any() or (b.max(0) < a.min(0)).any():
        return False
    rows = np.r_[np.c_[a, np.ones(len(a))], -np.c_[b, np.ones(len(b))]]
    return linprog(np.zeros(4), A_ub=rows, b_ub=-np.ones(len(rows)), bounds=(None, None), method="highs").status == 2
