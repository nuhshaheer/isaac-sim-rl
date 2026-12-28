"""Robot model check: is the file made by build_urdf.py correct and believable?

What this program does
    It reads mycobot_280_m5.urdf and tests it: the names and order of the joints, their limits, the weights, the shapes,
    and whether the motors are strong enough to hold the arm up. It compares positions with the real-arm program
    mount_reach_test.py, whose numbers agreed with the real arm.

Why
    A wrong number in the model would not cause an error. The simulated arm would simply behave unlike the real one.

How to run it (PowerShell, from the project's main folder). It needs no simulator and no arm.
    C:/dev/IsaacLab/.venv/Scripts/python.exe -I assets/mycobot_280_m5/check_urdf.py

How to read the result
    Every line should start with PASS, and the last line should say 0 failures.

Words used below
    Link, hull and inertia are explained in build_urdf.py. "Effort" is the most turning force a motor may use.
"""
import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import trimesh
from trimesh.transformations import euler_matrix, rotation_matrix

HERE = Path(__file__).resolve().parent
LIMITS_DEG = [(-168, 168), (-140, 140), (-150, 150), (-150, 150), (-155, 160), (-180, 180)]  # official URDF
FIRMWARE_DEG = [168, 140, 150, 150, 165, 180]                                                # arm B, 2026-12-16
PAYLOAD = 0.25   # kg at the flange
failures = 0


def report(ok, text):
    """Print one result, and count it if it failed.

    Args:
        ok: Whether the check passed.
        text: What was checked.
    """
    global failures
    failures += not ok
    print("PASS:" if ok else "FAIL:", text)


def frame(el):
    """Read where a part sits relative to the part before it.

    Args:
        el: A joint or a shape from the robot file.
    """
    o = el.find("origin")
    m = euler_matrix(*map(float, o.get("rpy").split()), "sxyz")
    m[:3, 3] = [float(v) for v in o.get("xyz").split()]
    return m


robot = ET.parse(HERE / "mycobot_280_m5.urdf").getroot()
links = {el.get("name"): el for el in robot.findall("link")}
joints = robot.findall("joint")


def fk(q):
    """Work out where every link is for given joint angles, starting at the base and working along the arm.

    Args:
        q: The six joint angles in radians.

    Returns:
        The pose of each link, by name.
    """
    pose = {"base_link": np.eye(4)}
    for joint, a in zip(joints, q):
        pose[joint.find("child").get("link")] = (
            pose[joint.find("parent").get("link")] @ frame(joint) @ rotation_matrix(a, [0, 0, 1]))
    return pose


# Check 1: names, order and turning directions.
report([j.get("name") for j in joints] == [f"joint{i}" for i in range(1, 7)], "joints are joint1 to joint6, in order")
children = [j.find("child").get("link") for j in joints]
report(sorted([*children, "base_link"]) == sorted(links), "one chain from base_link; no loose links")
report(all(j.find("axis").get("xyz") == "0 0 1" for j in joints), "every joint turns about its own z axis")

# Check 2: how far and how fast each joint may turn.
lim = np.degrees([[float(j.find("limit").get(k)) for k in ("lower", "upper")] for j in joints])
report(np.abs(lim - LIMITS_DEG).max() < 0.1, "joint limits equal the official URDF's")
report((np.abs(lim).max(axis=1) <= np.array(FIRMWARE_DEG) + 0.1).all(), "joint limits are inside arm B's firmware limits")
report(all(float(j.find("limit").get("velocity")) > 0 for j in joints), "velocity limits are above zero")

# Check 3: positions. The geometry the real-arm script uses, which agreed with arm B within 10 mm on 2026-12-26.
spec = importlib.util.spec_from_file_location("reach", HERE.parents[1] / "hardware/mycobot/mount_reach_test.py")
reach = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reach)
rng = np.random.default_rng(0)
err = max(np.linalg.norm(fk(np.radians(q))["flange"][:3, 3] * 1000 - reach.points(q)[-1])
          for q in rng.uniform(*np.array(LIMITS_DEG, float).T, (200, 6)))
report(err < 0.05, f"flange position matches mount_reach_test.py in 200 random poses (worst {err:.4f} mm)")

# Check 4: weights. The inertia numbers must describe an object that could exist.
mass, com = {}, {}
for name, el in links.items():
    i = el.find("inertial")
    mass[name], com[name] = float(i.find("mass").get("value")), frame(i)[:3, 3]
    t = {k: float(v) for k, v in i.find("inertia").attrib.items()}
    e = np.linalg.eigvalsh([[t["ixx"], t["ixy"], t["ixz"]], [t["ixy"], t["iyy"], t["iyz"]], [t["ixz"], t["iyz"], t["izz"]]])
    report(e[0] > 0 and e[0] + e[1] >= e[2] * 0.999, f"{name}: {mass[name] * 1000:.0f} g, inertia is physically possible")
report(abs(sum(mass.values()) - 0.85) < 1e-3, f"masses add up to {sum(mass.values()):.3f} kg")

# Check 5: shapes. Each hull must cover its part, and neighbouring parts must meet when the arm stands upright.
boxes = {}
for name, el in links.items():
    for kind in ("visual", "collision"):
        part = el.find(kind)
        mesh = trimesh.load(HERE / part.find("geometry/mesh").get("filename"))
        mesh.apply_transform(fk(np.zeros(6))[name] @ frame(part))
        if kind == "visual":
            boxes[name] = mesh.bounds
        else:
            report(mesh.is_watertight and np.abs(mesh.bounds - boxes[name]).max() < 1e-4,
                   f"{name}: hull is closed and covers the visual mesh ({len(mesh.faces)} faces)")
order = ["base_link", *children]
report(all((np.minimum(boxes[a][1], boxes[b][1]) - np.maximum(boxes[a][0], boxes[b][0])).min() > -0.002
           for a, b in zip(order, order[1:])), "upright: neighbouring links touch (no part is turned or misplaced)")

# Check 6: strength. Find the hardest pose for each joint among 5000 random ones, with 250 g at the flange.
worst = np.zeros(6)
for q in rng.uniform(*np.radians(np.array(LIMITS_DEG, float)).T, (5000, 6)):
    pose = fk(q)
    points = [(mass[n], (pose[n] @ [*com[n], 1])[:3]) for n in order] + [(PAYLOAD, pose["flange"][:3, 3])]
    for k in range(6):
        at, axis = pose[children[k]][:3, 3], pose[children[k]][:3, 2]
        load = sum(np.cross(p - at, [0, 0, -9.81 * m]) for m, p in points[k + 1:])
        worst[k] = max(worst[k], abs(load @ axis))
effort = np.array([float(j.find("limit").get("effort")) for j in joints])
report((effort > 1.5 * worst).all(), f"effort {effort.tolist()} N*m is over 1.5x the holding torque with 250 g: {worst.round(2).tolist()}")
print(f"SUMMARY: {failures} failure(s)")
raise SystemExit(failures > 0)
