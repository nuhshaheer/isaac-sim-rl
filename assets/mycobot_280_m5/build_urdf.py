"""Robot model builder: make the arm's simulation file from the manufacturer's files, with their mistakes corrected.

What this program does
    1. Reads Elephant Robotics' own description of the arm and the 3D shape of each part.
    2. Corrects the problems in it. README.md, in this folder, lists each one and the reason.
    3. Writes mycobot_280_m5.urdf and the shapes in meshes/, next to this program.

Why
    The simulated arm must match the real one, or what it learns will not work in real life. Making the corrections in a
    program means that they can be read and repeated. So never edit the .urdf file by hand: change this program instead.

How to run it (PowerShell, from the project's main folder)
    C:/dev/IsaacLab/.venv/Scripts/python.exe -I assets/mycobot_280_m5/build_urdf.py SOURCE_DIR
    SOURCE_DIR is a folder with mycobot_280_m5.urdf and joint1.dae to joint7.dae from mycobot_ros2, commit 98fe056bdb9c.
    Run check_urdf.py afterwards.

Words used below
    URDF     A text file that describes a robot: its parts, how they are joined, their weights and their limits.
    Link     One solid part of the arm. A joint connects two links.
    Mesh     A 3D shape made of small triangles.
    Hull     A part's shape as if it were shrink-wrapped. Simple shapes make collisions fast to calculate.
    Inertia  How hard it is to start or stop something turning. It depends on the weight and where that weight sits.

Units
    Metres, kilograms, radians and newton-metres.
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import trimesh
from trimesh.transformations import euler_matrix

TOTAL_MASS = 0.85      # kg, whole arm: Elephant Robotics' spec sheet (their parameters page says 0.80)
# ESTIMATES, not published values. Replace them once arm B has been measured (TODO P3).
VELOCITY = 3.14        # rad/s
EFFORT = {1: 5.0, 2: 5.0, 3: 5.0, 4: 1.5, 5: 1.5, 6: 1.5}   # N*m

# official link name -> (new name, colour). g_base is dropped: the user's arm has no G Base.
LINKS = {"joint1": ("base_link", "0.85 0.85 0.85 1"), "joint2": ("link1", "0.95 0.95 0.95 1"),
         "joint3": ("link2", "0.95 0.95 0.95 1"), "joint4": ("link3", "0.95 0.95 0.95 1"),
         "joint5": ("link4", "0.95 0.95 0.95 1"), "joint6": ("link5", "0.95 0.95 0.95 1"),
         "joint6_flange": ("flange", "0.3 0.3 0.3 1")}
# official joint name -> the firmware's joint number
JOINTS = {"joint2_to_joint1": 1, "joint3_to_joint2": 2, "joint4_to_joint3": 3,
          "joint5_to_joint4": 4, "joint6_to_joint5": 5, "joint6output_to_joint6": 6}


def fmt(values):
    """Write numbers as text with spaces between them, the way a URDF file wants them."""
    return " ".join(f"{v:.8g}" for v in values)


def main(src):
    """Build the model.

    Args:
        src: The folder with the manufacturer's files.
    """
    out = Path(__file__).resolve().parent
    (out / "meshes").mkdir(exist_ok=True)
    official = ET.parse(src / "mycobot_280_m5.urdf").getroot()
    robot = ET.Element("robot", name="mycobot_280_m5")

    # Part 1: read each part, save its shape and hull, and move the hull into place for the weight sums.
    links = []
    for link in official.findall("link"):
        if link.get("name") not in LINKS:
            continue
        name, colour = LINKS[link.get("name")]
        visual = link.find("visual")
        xyz, rpy = ([float(v) for v in visual.find("origin").get(k).split()] for k in ("xyz", "rpy"))
        dae = visual.find("geometry/mesh").get("filename").split("/")[-1]
        # Raw coordinates, in metres. The files' Y_UP tag is wrong and is ignored on purpose.
        mesh = trimesh.load(src / dae, force="scene").to_geometry()
        hull = mesh.convex_hull
        mesh.export(out / "meshes" / f"{name}.stl")
        hull.export(out / "meshes" / f"{name}_hull.stl")
        hull = hull.copy()
        transform = euler_matrix(*rpy, "sxyz")
        transform[:3, 3] = xyz
        hull.apply_transform(transform)      # into the link's frame, for the mass properties
        links.append((name, colour, xyz, rpy, hull))

    # Part 2: share the arm's total weight between the parts by size, and write each part to the new file.
    density = TOTAL_MASS / sum(hull.volume for *_, hull in links)
    for name, colour, xyz, rpy, hull in links:
        hull.density = density
        inertia = hull.moment_inertia        # about the centre of mass, link axes
        el = ET.SubElement(robot, "link", name=name)
        inertial = ET.SubElement(el, "inertial")
        ET.SubElement(inertial, "origin", xyz=fmt(hull.center_mass), rpy="0 0 0")
        ET.SubElement(inertial, "mass", value=f"{hull.mass:.6g}")
        ET.SubElement(inertial, "inertia", {f"i{'xyz'[a]}{'xyz'[b]}": f"{inertia[a, b]:.6g}"
                                            for a in range(3) for b in range(a, 3)})
        for kind, file in (("visual", f"{name}.stl"), ("collision", f"{name}_hull.stl")):
            part = ET.SubElement(el, kind)
            ET.SubElement(part, "origin", xyz=fmt(xyz), rpy=fmt(rpy))
            ET.SubElement(ET.SubElement(part, "geometry"), "mesh", filename=f"meshes/{file}")
            if kind == "visual":
                ET.SubElement(ET.SubElement(part, "material", name=f"{name}_colour"), "color", rgba=colour)
        print(f"{name:10s} {hull.mass * 1000:6.1f} g")

    # Part 3: write the six joints, named after the numbers that the real arm uses.
    for joint in official.findall("joint"):
        if joint.get("name") not in JOINTS:
            continue
        n = JOINTS[joint.get("name")]
        el = ET.SubElement(robot, "joint", name=f"joint{n}", type="revolute")
        origin, limit = joint.find("origin"), joint.find("limit")
        ET.SubElement(el, "parent", link=LINKS[joint.find("parent").get("link")][0])
        ET.SubElement(el, "child", link=LINKS[joint.find("child").get("link")][0])
        ET.SubElement(el, "origin", {k: " ".join(origin.get(k).split()) for k in ("xyz", "rpy")})
        ET.SubElement(el, "axis", xyz=" ".join(joint.find("axis").get("xyz").split()))
        ET.SubElement(el, "limit", lower=limit.get("lower"), upper=limit.get("upper"),
                      effort=str(EFFORT[n]), velocity=str(VELOCITY))

    ET.indent(robot, "  ")
    robot.insert(0, ET.Comment(" Generated by build_urdf.py; edit that script, not this file. Masses, inertias, "
                               "effort and velocity are estimates (README.md). "))
    robot[0].tail = "\n  "
    ET.ElementTree(robot).write(out / "mycobot_280_m5.urdf", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
