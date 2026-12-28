"""The settings of the ring task: the world, what the policy sees and does, the score, and the timing.

What this file does
    It is a set of lists, one per topic. Isaac Lab reads them and builds the training world from them. The code that does
    the work is in parts.py ("ours" below) or in Isaac Lab itself ("mdp").

Where to change things
    How the arm is scored      RewardsCfg (the "weight" says how much each part counts; negative means a penalty)
    What the policy can see    ObservationsCfg
    How fast the arm may move  STEP
    How long a try lasts       RingReachEnvCfg, episode_length_s

Units
    Metres, radians and seconds.
"""
import numpy as np
import trimesh
from arm_model import EDGE_TO_ARM, MOUNT_H, TABLE, mount_mesh
from buzz_track import ring_mesh
from isaaclab_newton.physics import MJWarpSolverCfg, NewtonCfg
from isaaclab_newton.sim.schemas import NewtonArticulationCfg

import isaaclab.envs.mdp as mdp
import isaaclab.sim as sim_utils
from isaaclab.actuators import ImplicitActuatorCfg
from isaaclab.assets import ArticulationCfg, AssetBaseCfg
from isaaclab.envs import ManagerBasedRLEnvCfg
from isaaclab.managers import EventTermCfg, ObservationGroupCfg, ObservationTermCfg, RewardTermCfg, SceneEntityCfg
from isaaclab.managers import TerminationTermCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import configclass
from isaaclab.visualizers import VisualizerCfg

from . import parts as ours

USD = "C:/dev/mycobot-usd/mycobot_280_m5/mycobot_280_m5.usda"      # the arm, converted from our URDF
JOINTS = [f"joint{i}" for i in range(1, 7)]
STEP = 0.05             # the most a joint may move per decision: 0.05 rad, 20 times a second = 57 degrees per second

RING_COLOUR = (0.10, 0.35, 0.85)
ARM = SceneEntityCfg("robot", joint_names=JOINTS, preserve_order=True)


def shape(mesh: trimesh.Trimesh, colour, solid: bool = False) -> sim_utils.MeshFileCfg:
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
    """Everything in the virtual world. It is the same setup as in follow_track_test.py, without the track.

    Attributes:
        light: Lights the scene so that it can be seen.
        table: A box the size of the real table. Solid.
        mount: The 3D-printed base. Solid.
        robot: The arm and its six motors.
        ring: The ring and its stick, attached to the flange. A picture only, without weight.
    """

    light = AssetBaseCfg(prim_path="/World/Light",
                         spawn=sim_utils.DomeLightCfg(intensity=3000.0, color=(0.75, 0.75, 0.75)))
    table = AssetBaseCfg(
        prim_path="{ENV_REGEX_NS}/Table",
        init_state=AssetBaseCfg.InitialStateCfg(pos=(TABLE[0] / 2 - EDGE_TO_ARM, 0.0, -MOUNT_H - TABLE[2] / 2)),
        spawn=sim_utils.CuboidCfg(size=TABLE, collision_props=[sim_utils.UsdPhysicsCollisionCfg()],
                                  visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.16, 0.06, 0.04))))
    mount = AssetBaseCfg(prim_path="{ENV_REGEX_NS}/Mount", spawn=shape(mount_mesh(), (0.9, 0.9, 0.88), solid=True))
    robot = ArticulationCfg(
        prim_path="{ENV_REGEX_NS}/Robot",
        # The arm's "normal" pose is the average of all the practice poses. The policy sees its angles relative to this.
        init_state=ArticulationCfg.InitialStateCfg(
            joint_pos=dict(zip(JOINTS, ours.load_goals("train_joints").mean(axis=0).tolist()))),
        spawn=sim_utils.UsdFileCfg(usd_path=USD, articulation_props=[NewtonArticulationCfg(self_collision_enabled=False)]),
        # The converter's default motor strength. It has not been matched to the real arm yet.
        actuators={"arm": ImplicitActuatorCfg(joint_names_expr=["joint[1-6]"], stiffness=100.0, damping=1.0)})
    ring = AssetBaseCfg(prim_path="{ENV_REGEX_NS}/Robot/Geometry/base_link/link1/link2/link3/link4/link5/flange/Ring",
                        spawn=shape(ring_mesh(), RING_COLOUR))


@configclass
class CommandsCfg:
    """What the arm is asked to do: bring the ring to a goal."""

    ring_goal = ours.RingGoalCfg()


@configclass
class ActionsCfg:
    """What the policy controls: a small change to each of the six joint angles."""

    joints = ours.SmallStepsCfg(asset_name="robot", joint_names=JOINTS, preserve_order=True, scale=STEP)


@configclass
class ObservationsCfg:
    """What the policy sees: 24 numbers. There is no camera."""

    @configclass
    class PolicyCfg(ObservationGroupCfg):
        """The numbers, in this order.

        Attributes:
            joint_angles: The six joint angles, relative to the normal pose.
            joint_speeds: How fast the six joints are turning.
            to_goal: How far the ring still has to move (3 numbers) and turn (3 numbers).
            last_action: The six numbers the policy chose last time, which helps it to move smoothly.
        """

        joint_angles = ObservationTermCfg(func=mdp.joint_pos_rel, params={"asset_cfg": ARM})
        joint_speeds = ObservationTermCfg(func=mdp.joint_vel_rel, params={"asset_cfg": ARM})
        to_goal = ObservationTermCfg(func=mdp.generated_commands, params={"command_name": "ring_goal"})
        last_action = ObservationTermCfg(func=mdp.last_action)

        def __post_init__(self):
            """Join the four groups of numbers into one row."""
            self.concatenate_terms = True

    policy: PolicyCfg = PolicyCfg()


@configclass
class EventsCfg:
    """What happens at the start of each try."""

    start = EventTermCfg(func=ours.start_at_random, mode="reset", params={"asset_cfg": ARM})


@configclass
class RewardsCfg:
    """The score. At every decision, each part is multiplied by its weight and they are all added up.

    Attributes:
        distance: Being far away costs points, so moving closer always helps.
        near: A bonus that rises steeply over the last few centimetres.
        tilt: Holding the ring at the wrong angle costs points.
        at_goal: A bonus for every moment spent within 5 mm and 5 degrees of the goal.
        too_low: A penalty for bringing the ring down to the table.
        jerky: A small penalty for changing the movement suddenly.
        effort: A small penalty for large movements, so the arm rests once it has arrived.
    """

    distance = RewardTermCfg(func=ours.ring_distance, weight=-2.0)
    near = RewardTermCfg(func=ours.ring_near, weight=1.0, params={"scale": 0.02})
    tilt = RewardTermCfg(func=ours.ring_tilt, weight=-0.3)
    at_goal = RewardTermCfg(func=ours.ring_at_goal, weight=1.0)
    too_low = RewardTermCfg(func=ours.ring_too_low, weight=-2.0, params={"height": 0.035})
    jerky = RewardTermCfg(func=mdp.action_rate_l2, weight=-0.01)
    effort = RewardTermCfg(func=mdp.action_l2, weight=-0.01)


@configclass
class TerminationsCfg:
    """When a try ends: only when the time is up. Reaching the goal early means holding the ring there."""

    time_out = TerminationTermCfg(func=mdp.time_out, time_out=True)


@configclass
class RingReachEnvCfg(ManagerBasedRLEnvCfg):
    """All of the lists above in one place, plus the timing and the physics settings."""

    scene: SceneCfg = SceneCfg(num_envs=2048, env_spacing=1.2)      # --num_envs changes the number of arms
    commands: CommandsCfg = CommandsCfg()
    actions: ActionsCfg = ActionsCfg()
    observations: ObservationsCfg = ObservationsCfg()
    events: EventsCfg = EventsCfg()
    rewards: RewardsCfg = RewardsCfg()
    terminations: TerminationsCfg = TerminationsCfg()

    def __post_init__(self):
        """Set the timing, the physics engine and the camera."""
        self.sim.dt = 1 / 120               # the physics clock ticks 120 times a second
        # The policy decides once every 6 ticks: 20 times a second. The real arm loses messages at 24 and more (D-016).
        self.decimation = 6
        self.sim.render_interval = self.decimation
        self.episode_length_s = 4.0         # one try lasts 4 seconds
        # The same physics settings as follow_track_test.py, where the arm behaved well.
        self.sim.physics = NewtonCfg(solver_cfg=MJWarpSolverCfg(njmax=200, nconmax=50, cone="pyramidal",
                                                                integrator="implicitfast", impratio=1), num_substeps=2)
        self.sim.default_visualizer_cfg = VisualizerCfg(eye=(1.6, -1.6, 1.2))
