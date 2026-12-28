"""Joint range test: does the simulated robot arm move the way it should?

What this program does
    1. Builds a small virtual world: the table, the 3D-printed base, and the myCobot 280 arm standing on it.
    2. Swings each of the arm's six joints, one at a time, one way, then the other way, then back to upright.
    3. Compares the angle each joint was told to reach with the angle it really reached, and prints the difference.

Why
    A robot is only worth training in simulation if its simulated body works. This test shows joints that turn the
    wrong way, droop, shake or get stuck, before any training time is spent. It does not show that the simulated
    motors match the real ones: their strength settings are still default values.

How to run it (PowerShell). It needs the robot file made by convert_urdf.py, see docs/environment_setup.md section 8.
    cd C:\\dev\\IsaacLab
    uv run --locked python "<this repo>\\sim\\joint_range_test.py" --viz newton_gl

Words used below
    Joint      A motorised hinge. Joint 1 is at the base, joint 6 turns the flange at the tip.
    Upright    Every joint at 0 degrees: the arm points straight up.
    Target     The angle a joint is told to go to.
    Error      The angle it reached minus the target. 0 is perfect.
    Step       One tick of the simulation's clock, 1/120 of a second.
    Stiffness  How hard a motor pulls towards its target, like the strength of a spring.
    Damping    How much a motor resists speed, like a brake. It stops the spring from bouncing.

Units and directions
    The simulator works in metres, kilograms, seconds and radians. This file prints degrees because they are easier
    to read. x points forward from the arm (across the table's short side), y points to its left, z points up.
    The point (0, 0, 0) is the centre of the arm's underside, which is also the top of the base.
"""
import argparse
import math
import time

from isaaclab.app import add_launcher_args, launch_simulation

# ----------------------------------------------------------------------------------------------------------------------
# Options that can be added to the command, for example: --stiffness 20
# They must be read before the rest of Isaac Lab is loaded, which is why more imports follow further down.
# ----------------------------------------------------------------------------------------------------------------------
parser = argparse.ArgumentParser(description="Move each myCobot joint through its range.")
parser.add_argument("--usd", default="C:/dev/mycobot-usd/mycobot_280_m5/mycobot_280_m5.usda",
                    help="the robot file to load")
parser.add_argument("--stiffness", type=float, default=100.0, help="motor stiffness [N*m/rad]")
parser.add_argument("--damping", type=float, default=1.0, help="motor damping [N*m*s/rad]")
parser.add_argument("--speed", type=float, default=60.0, help="average joint speed [deg/s]")
add_launcher_args(parser)       # adds Isaac Lab's own options, such as --viz (open a window) and --device
args = parser.parse_args()

import numpy as np  # noqa: E402
import torch  # noqa: E402
from arm_model import EDGE_TO_ARM, MOUNT_H, TABLE, mount_mesh  # noqa: E402
from isaaclab_newton.physics import MJWarpSolverCfg, NewtonCfg  # noqa: E402
from isaaclab_newton.sim.schemas import NewtonArticulationCfg  # noqa: E402

import isaaclab.sim as sim_utils  # noqa: E402
from isaaclab.actuators import ImplicitActuatorCfg  # noqa: E402
from isaaclab.assets import ArticulationCfg, AssetBaseCfg  # noqa: E402
from isaaclab.scene import InteractiveSceneCfg  # noqa: E402
from isaaclab.utils import configclass, instantiate  # noqa: E402

# ----------------------------------------------------------------------------------------------------------------------
# Settings (the sizes of the table and base are in arm_model.py)
# ----------------------------------------------------------------------------------------------------------------------
JOINTS = [f"joint{i}" for i in range(1, 7)]     # "joint1" to "joint6"

# How far each joint swings either way from upright, in degrees (joint 1 first).
# Joint 2 stops at 90, where the arm is level, because further would aim it at the table.
# Joint 4 stops at 125, because at about 135 the flange could touch the upper arm.
# If you change these, run route_check.py: it checks that the arm would not hit itself or the base.
SWING = [160, 90, 140, 125, 145, 170]

HOLD = 1.0                          # seconds to wait at each stop, so the arm settles before it is measured
DT = 1 / 120                        # length of one simulation step, in seconds


# ----------------------------------------------------------------------------------------------------------------------
# The virtual world
# ----------------------------------------------------------------------------------------------------------------------
MOUNT = mount_mesh()      # the shape of the 3D-printed base


@configclass
class SceneCfg(InteractiveSceneCfg):
    """The list of everything in the virtual world.

    Newton, the physics engine, only simulates what is listed here. Isaac Lab reads the list and builds each item.

    "{ENV_REGEX_NS}" in a name means "inside this copy of the world". This test uses one copy, but training runs
    thousands of copies at once.

    Attributes:
        light: Lights the scene so that it can be seen. It has no effect on the physics.
        table: A plain box the size of the real table. It cannot move.
        mount: The 3D-printed base. It cannot move. For collisions it counts as a solid block.
        robot: The arm and its six motors.
    """

    light = AssetBaseCfg(prim_path="/World/Light",
                         spawn=sim_utils.DomeLightCfg(intensity=3000.0, color=(0.75, 0.75, 0.75)))
    table = AssetBaseCfg(
        prim_path="{ENV_REGEX_NS}/Table",
        # A box is positioned by its middle, so shift it to put its edge and its top surface in the right place.
        init_state=AssetBaseCfg.InitialStateCfg(pos=(TABLE[0] / 2 - EDGE_TO_ARM, 0.0, -MOUNT_H - TABLE[2] / 2)),
        spawn=sim_utils.CuboidCfg(size=TABLE, collision_props=[sim_utils.UsdPhysicsCollisionCfg()],
                                  visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.16, 0.06, 0.04))))
    mount = AssetBaseCfg(
        prim_path="{ENV_REGEX_NS}/Mount",
        spawn=sim_utils.MeshFileCfg(
            mesh=sim_utils.MeshFileCfg.TriangleMeshCfg(vertices=MOUNT.vertices.view(np.ndarray),
                                                        faces=MOUNT.faces.view(np.ndarray)),
            collision_props=[sim_utils.UsdPhysicsCollisionCfg()],
            mesh_collision_props=[sim_utils.UsdPhysicsMeshCollisionCfg(mesh_approximation_name="convexHull")],
            visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.9, 0.9, 0.88))))
    robot = ArticulationCfg(
        prim_path="{ENV_REGEX_NS}/Robot",
        # The arm's parts pass through each other in this test. route_check.py checks for that separately.
        spawn=sim_utils.UsdFileCfg(usd_path=args.usd,
                                   articulation_props=[NewtonArticulationCfg(self_collision_enabled=False)]),
        # One motor per joint, each working like a spring with a brake:
        #     torque = stiffness * (target angle - actual angle) - damping * speed
        # The strongest torque and highest speed allowed come from the robot file.
        actuators={"arm": ImplicitActuatorCfg(joint_names_expr=["joint[1-6]"], stiffness=args.stiffness,
                                              damping=args.damping)})


# ----------------------------------------------------------------------------------------------------------------------
# The test
# ----------------------------------------------------------------------------------------------------------------------
def run(sim, robot) -> None:
    """Swing every joint through its range and print how closely it followed its targets.

    Args:
        sim: The running simulation: the clock, the physics and the window.
        robot: The arm. It is used both to send targets and to read back the real angles.
    """
    # The simulator keeps the joints in its own order. This finds where joint1 to joint6 are in that order.
    ids = [robot.joint_names.index(name) for name in JOINTS]

    # Show the limits the simulator is really using, to catch any that were lost when the robot was imported.
    limits = robot.data.joint_pos_limits.torch[0, ids]
    speed_limits = robot.data.joint_vel_limits.torch[0, ids]
    torque_limits = robot.data.joint_effort_limits.torch[0, ids]
    print("\nLimits the simulator is using:")
    for i, name in enumerate(JOINTS):
        low, high = (math.degrees(v) for v in limits[i].tolist())
        print(f"  {name}: {low:7.1f} to {high:6.1f} deg, {math.degrees(speed_limits[i]):6.1f} deg/s, "
              f"{float(torque_limits[i]):.1f} N*m")

    target = torch.zeros(6, device=sim.device)      # the angle each joint is told to go to, in radians
    started, steps = time.perf_counter(), 0         # when the test began, and how many steps it has taken

    def step():
        """Move the simulation forward by one step (1/120 of a second).

        This is the heart of the program, and training a policy uses the same cycle: say where to go, let time pass,
        then look at what happened. Here the program picks the targets. In training, the policy picks them.

        Returns:
            The error of each joint in degrees, or None if the window has been closed.
        """
        nonlocal steps
        if not sim.is_running():
            return None
        robot.actuators.target_command.set_position_index(value=target[None], joint_ids=ids)    # 1. set the targets
        robot.write_data_to_sim()                                                               # 2. send them
        sim.step(render=steps % 2 == 0)     # 3. let 1/120 s pass (the picture is redrawn every second step)
        robot.update(DT)                    # 4. read back what the arm did
        steps += 1
        if args.visualizer:
            # The computer can simulate faster than real life, so wait for the clock to make the motion watchable.
            time.sleep(max(0.0, started + steps * DT - time.perf_counter()))
        return torch.rad2deg(robot.data.joint_pos.torch[0, ids] - target)

    def go(joint, end):
        """Turn one joint smoothly to a new angle, then wait for it to settle.

        Args:
            joint: Which joint to move, counting from 0 (0 is joint1, 5 is joint6).
            end: The angle to go to, in degrees.

        Returns:
            Two results: the moving joint's largest error on the way, and the error of all six joints after settling,
            in degrees. None if the window has been closed.
        """
        start = math.degrees(float(target[joint]))
        count = max(1, round(abs(end - start) / args.speed / DT))       # how many steps the move takes
        moving = 0.0
        for k in range(1, count + 1):
            # Slide the target from start to end along a smooth curve: slow, then faster, then slow again.
            # Jumping straight to the end would jerk the arm.
            target[joint] = math.radians(start + (end - start) * (1 - math.cos(math.pi * k / count)) / 2)
            err = step()
            if err is None:
                return None
            moving = max(moving, abs(float(err[joint])))
        for _ in range(round(HOLD / DT)):       # stand still for HOLD seconds
            err = step()
            if err is None:
                return None
        return moving, err.tolist()

    # Stand still in the upright pose first, so the test starts from rest.
    if go(0, 0.0) is None:
        return

    # Move each joint in turn: one way, the other way, back to upright. Remember the largest errors.
    print("\nTold / reached / error, all in degrees")
    worst_rest = [0.0] * 6
    worst_moving = [0.0] * 6
    for j, name in enumerate(JOINTS):
        for end in (SWING[j], -SWING[j], 0):
            result = go(j, end)
            if result is None:
                print("Window closed before the test finished.")
                return
            moving, rest = result
            worst_moving[j] = max(worst_moving[j], moving)
            worst_rest = [max(w, abs(r)) for w, r in zip(worst_rest, rest)]     # all joints, not only the moving one
            print(f"  {name}: {end:7.1f} / {end + rest[j]:7.1f} / {rest[j]:+6.2f}")

    print("\nLargest error     at rest   while moving")
    for name, rest, moving in zip(JOINTS, worst_rest, worst_moving):
        print(f"  {name}:       {rest:6.2f}     {moving:6.2f} deg")
    # Pass if every joint always settled within 2 degrees. "isfinite" catches a simulation that has blown up.
    ok = all(math.isfinite(e) and e < 2.0 for e in worst_rest)
    print("\nRESULT:", "every joint reached every target within 2 degrees" if ok else
          "at least one joint missed a target by 2 degrees or more")

    # Keep the window open to look around, until it is closed.
    if args.visualizer:
        print("Close the viewer window to finish.")
        while step() is not None:
            pass


def main() -> None:
    """Start the simulator, build the world, run the test and shut everything down."""
    # Settings for Newton's solver, the part that works out forces and contacts. They follow Isaac Lab's Franka reach
    # example, with room for more contacts. num_substeps=2 splits every step in two, for accuracy.
    physics = NewtonCfg(solver_cfg=MJWarpSolverCfg(njmax=200, nconmax=50, cone="pyramidal",
                                                   integrator="implicitfast", impratio=1), num_substeps=2)
    sim_cfg = sim_utils.SimulationCfg(device=args.device, dt=DT, physics=physics)
    with launch_simulation(sim_cfg, args):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view((0.95, -0.75, 0.55), (0.1, 0.0, 0.12))      # where the camera is, and what it looks at
        scene = instantiate(SceneCfg(num_envs=1, env_spacing=0.0))      # build everything listed in SceneCfg
        sim.reset()                                                     # hand the world to the physics engine
        run(sim, scene["robot"])


if __name__ == "__main__":
    main()
