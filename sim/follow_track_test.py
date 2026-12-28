"""Follow-the-track test: can the simulated arm carry the ring along the track without touching it?

What this program does
    1. Builds the virtual world: the table, the 3D-printed base, the arm with a ring on a stick, and the wavy track.
    2. Carries the ring from the arm's right to its left along the track, then back again.
    3. Measures the gap between the ring and the track at every step, counts touches, and prints a report.

Why
    buzz_track.py has already shown that the arm can reach every part of the track. This test adds real physics: weight,
    motors that lag behind, and motion. If it passes, the design is worth building.

    No learning happens here. The arm replays joint angles that were worked out beforehand. It shows that the game can be
    won, and gives a score to compare a trained policy with later.

How to run it (PowerShell). The design itself is set at the top of buzz_track.py.
    cd C:\\dev\\IsaacLab
    uv run --locked python "<this repo>\\sim\\follow_track_test.py" --viz newton_gl

How a touch is detected
    The ring and track are pictures only: the simulator would let them pass through each other. The program measures the
    distance between them itself, and calls it a touch when there is no space left. The real game uses an Arduino.

Words used below
    Gap      The empty space between the ring's metal and the track's surface.
    Plan     The list of joint angles that carries the ring along the track.
    Flange   The round plate at the end of the arm, where the ring's stick is attached.
    Step     One tick of the simulation's clock, 1/120 of a second.
"""
import argparse
import math
import time

from isaaclab.app import add_launcher_args, launch_simulation

# ----------------------------------------------------------------------------------------------------------------------
# Options that can be added to the command, for example: --speed 40
# They must be read before the rest of Isaac Lab is loaded, which is why more imports follow further down.
# ----------------------------------------------------------------------------------------------------------------------
parser = argparse.ArgumentParser(description="Carry the ring along the buzz wire track and back.")
parser.add_argument("--usd", default="C:/dev/mycobot-usd/mycobot_280_m5/mycobot_280_m5.usda",
                    help="the robot file to load")
parser.add_argument("--stiffness", type=float, default=100.0, help="motor stiffness [N*m/rad]")
parser.add_argument("--damping", type=float, default=1.0, help="motor damping [N*m*s/rad]")
parser.add_argument("--speed", type=float, default=20.0, help="speed of the ring along the track [mm/s]")
add_launcher_args(parser)       # adds Isaac Lab's own options, such as --viz (open a window) and --device
args = parser.parse_args()

import numpy as np  # noqa: E402
import torch  # noqa: E402
from arm_model import EDGE_TO_ARM, MOUNT_H, TABLE, mount_mesh, part_poses  # noqa: E402
from buzz_track import END_MARGIN, make_plan, ring_gap, ring_mesh, track_line, track_mesh  # noqa: E402
from isaaclab_newton.physics import MJWarpSolverCfg, NewtonCfg  # noqa: E402
from isaaclab_newton.sim.schemas import NewtonArticulationCfg  # noqa: E402

import isaaclab.sim as sim_utils  # noqa: E402
from isaaclab.actuators import ImplicitActuatorCfg  # noqa: E402
from isaaclab.assets import ArticulationCfg, AssetBaseCfg  # noqa: E402
from isaaclab.scene import InteractiveSceneCfg  # noqa: E402
from isaaclab.utils import configclass, instantiate  # noqa: E402

JOINTS = [f"joint{i}" for i in range(1, 7)]     # "joint1" to "joint6"
HOLD = 1.0                                      # seconds to wait at each end of the track
DT = 1 / 120                                    # length of one simulation step, in seconds

print("Working out how the arm should move...")
PLAN = make_plan()                              # one row of six joint angles for each place along the track


# ----------------------------------------------------------------------------------------------------------------------
# The virtual world
# ----------------------------------------------------------------------------------------------------------------------
def shape(mesh, colour, solid: bool = False):
    """Describe a 3D shape to Isaac Lab.

    Args:
        mesh: The shape.
        colour: Its red, green and blue parts, each from 0 to 1.
        solid: True if things should bump into it. False makes it a picture only.
    """
    return sim_utils.MeshFileCfg(
        mesh=sim_utils.MeshFileCfg.TriangleMeshCfg(vertices=mesh.vertices.view(np.ndarray),
                                                   faces=mesh.faces.view(np.ndarray)),
        collision_props=[sim_utils.UsdPhysicsCollisionCfg()] if solid else None,
        mesh_collision_props=[sim_utils.UsdPhysicsMeshCollisionCfg(mesh_approximation_name="convexHull")] if solid
        else None,
        visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=colour))


@configclass
class SceneCfg(InteractiveSceneCfg):
    """The list of everything in the virtual world. Newton, the physics engine, only knows about what is listed here.

    Attributes:
        light: Lights the scene so that it can be seen.
        table: A plain box the size of the real table. It cannot move.
        mount: The 3D-printed base. It cannot move.
        track: The wavy track and its two posts, in copper. A picture only.
        robot: The arm and its six motors. Its starting pose has the ring already on the track, near the right-hand post.
        ring: The ring and its stick, in blue. It is attached to the flange, so it moves with the arm. A picture only:
            it has no weight here.
    """

    light = AssetBaseCfg(prim_path="/World/Light",
                         spawn=sim_utils.DomeLightCfg(intensity=3000.0, color=(0.75, 0.75, 0.75)))
    table = AssetBaseCfg(
        prim_path="{ENV_REGEX_NS}/Table",
        # A box is positioned by its middle, so shift it to put its edge and its top surface in the right place.
        init_state=AssetBaseCfg.InitialStateCfg(pos=(TABLE[0] / 2 - EDGE_TO_ARM, 0.0, -MOUNT_H - TABLE[2] / 2)),
        spawn=sim_utils.CuboidCfg(size=TABLE, collision_props=[sim_utils.UsdPhysicsCollisionCfg()],
                                  visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.16, 0.06, 0.04))))
    mount = AssetBaseCfg(prim_path="{ENV_REGEX_NS}/Mount", spawn=shape(mount_mesh(), (0.9, 0.9, 0.88), solid=True))
    track = AssetBaseCfg(prim_path="{ENV_REGEX_NS}/Track", spawn=shape(track_mesh(), (0.85, 0.40, 0.15)))
    robot = ArticulationCfg(
        prim_path="{ENV_REGEX_NS}/Robot",
        init_state=ArticulationCfg.InitialStateCfg(joint_pos=dict(zip(JOINTS, PLAN[0].tolist()))),
        spawn=sim_utils.UsdFileCfg(usd_path=args.usd,
                                   articulation_props=[NewtonArticulationCfg(self_collision_enabled=False)]),
        # One motor per joint, each working like a spring with a brake:
        #     torque = stiffness * (target angle - actual angle) - damping * speed
        actuators={"arm": ImplicitActuatorCfg(joint_names_expr=["joint[1-6]"], stiffness=args.stiffness,
                                              damping=args.damping)})
    ring = AssetBaseCfg(prim_path="{ENV_REGEX_NS}/Robot/Geometry/base_link/link1/link2/link3/link4/link5/flange/Ring",
                        spawn=shape(ring_mesh(), (0.10, 0.35, 0.85)))


# ----------------------------------------------------------------------------------------------------------------------
# The test
# ----------------------------------------------------------------------------------------------------------------------
def run(sim, robot) -> None:
    """Carry the ring along the track and back, and print how it went.

    Args:
        sim: The running simulation: the clock, the physics and the window.
        robot: The arm. It is used both to send targets and to read back the real angles.
    """
    # The simulator keeps the joints in its own order. This finds where joint1 to joint6 are in that order.
    ids = [robot.joint_names.index(name) for name in JOINTS]
    track_length = track_line()[2][-1] - 2 * END_MARGIN         # the part of the track the ring covers
    started, steps = time.perf_counter(), 0

    def step(progress):
        """Aim for a place along the track, and move the simulation forward by one step (1/120 of a second).

        Args:
            progress: Where the ring should be, from 0 (the arm's right) to 1 (the arm's left).

        Returns:
            The gap in metres, the largest joint error in degrees, and the joint speeds in degrees per second.
            None if the window has been closed.
        """
        nonlocal steps
        if not sim.is_running():
            return None
        # The plan has a limited number of rows, so blend the two nearest ones.
        place = progress * (len(PLAN) - 1)
        row = min(int(place), len(PLAN) - 2)
        aim = PLAN[row] + (PLAN[row + 1] - PLAN[row]) * (place - row)
        target = torch.tensor(aim[None], dtype=torch.float32, device=sim.device)
        robot.actuators.target_command.set_position_index(value=target, joint_ids=ids)
        robot.write_data_to_sim()
        sim.step(render=steps % 2 == 0)     # the picture is redrawn every second step
        robot.update(DT)
        steps += 1
        if args.visualizer:                 # wait for the clock, so the motion plays at its real speed
            time.sleep(max(0.0, started + steps * DT - time.perf_counter()))
        angles = robot.data.joint_pos.torch[0, ids].cpu().numpy().astype(float)
        speeds = robot.data.joint_vel.torch[0, ids].cpu().numpy()
        # Work out where the ring really is from the angles the arm really reached.
        gap = ring_gap(part_poses(angles)[-1])
        return gap, np.degrees(np.abs(angles - aim).max()), np.degrees(np.abs(speeds))

    def travel(name, start, end):
        """Carry the ring from one place on the track to another, wait a moment, and print the result.

        Args:
            name: What to call this trip in the report.
            start: Where to begin, from 0 to 1.
            end: Where to finish, from 0 to 1.

        Returns:
            The number of touches, or None if the window has been closed.
        """
        moving = max(1, round(track_length * 1000 / args.speed / DT))       # how many steps the trip takes
        gaps, errors, fastest = [], [], np.zeros(6)
        for k in range(1, moving + round(HOLD / DT) + 1):
            done = min(1.0, k / moving)
            smooth = (1 - math.cos(math.pi * done)) / 2                     # start and stop gently
            result = step(start + (end - start) * smooth)
            if result is None:
                return None
            gaps.append(result[0])
            errors.append(result[1])
            fastest = np.maximum(fastest, result[2])
        touching = np.array(gaps) <= 0
        touches = int(touching[0]) + int((touching[1:] & ~touching[:-1]).sum())     # count each new contact once
        print(f"\n{name}: {touches} touches")
        print(f"  smallest gap         {min(gaps) * 1000:6.1f} mm")
        print(f"  largest joint error  {max(errors):6.2f} deg")
        print("  fastest joint speeds " + "  ".join(f"{v:.0f}" for v in fastest) + "  deg/s (joints 1 to 6; limit 180)")
        return touches

    # Put the arm straight into its starting pose. Without this it would begin upright and swing hard towards the track.
    robot.write_joint_position_to_sim_index(position=robot.data.default_joint_pos.torch.clone())
    robot.write_joint_velocity_to_sim_index(velocity=robot.data.default_joint_vel.torch.clone())
    robot.reset()

    # Hold still first, so the arm has settled before the game begins.
    for _ in range(round(HOLD / DT)):
        if step(0.0) is None:
            return
    # Check that this program and the simulator agree on where the flange is. If not, the gaps would be wrong.
    angles = robot.data.joint_pos.torch[0, ids].cpu().numpy().astype(float)
    flange = robot.data.body_link_pos_w.torch[0, robot.body_names.index("flange")].cpu().numpy()
    print(f"\nFlange position, simulator against our own sums: "
          f"{np.linalg.norm(flange - part_poses(angles)[-1][:3, 3]) * 1000:.2f} mm apart (should be near 0)")

    total = 0
    for name, start, end in (("Right to left", 0.0, 1.0), ("Left to right", 1.0, 0.0)):
        touches = travel(name, start, end)
        if touches is None:
            print("Window closed before the test finished.")
            return
        total += touches
    print("\nRESULT:", "the ring went both ways without touching the track" if total == 0 else
          f"the ring touched the track {total} times")

    if args.visualizer:
        print("Close the viewer window to finish.")
        while step(0.0) is not None:
            pass


def main() -> None:
    """Start the simulator, build the world, run the test and shut everything down."""
    # The same physics settings as joint_range_test.py.
    physics = NewtonCfg(solver_cfg=MJWarpSolverCfg(njmax=200, nconmax=50, cone="pyramidal",
                                                   integrator="implicitfast", impratio=1), num_substeps=2)
    sim_cfg = sim_utils.SimulationCfg(device=args.device, dt=DT, physics=physics)
    with launch_simulation(sim_cfg, args):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view((0.75, -0.45, 0.45), (0.12, 0.0, 0.08))     # where the camera is, and what it looks at
        scene = instantiate(SceneCfg(num_envs=1, env_spacing=0.0))      # build everything listed in SceneCfg
        sim.reset()                                                     # hand the world to the physics engine
        run(sim, scene["robot"])


if __name__ == "__main__":
    main()
