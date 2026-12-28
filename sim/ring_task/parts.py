"""The working parts of the ring task: goals, movements, starting poses and the sums behind the score.

What this file does
    env_cfg.py is a list of settings. This file holds the code those settings switch on:
        RingGoal          hands each arm a goal, and measures how far its ring is from it
        SmallSteps        turns the policy's six numbers into small, speed-limited joint movements
        start_at_random   puts an arm in a random safe pose at the start of each try
        ring_distance and the functions after it: the separate parts of the score

Words used below
    Env         One copy of the virtual world, with one arm. Thousands run at once.
    Tensor      A table of numbers that the graphics card can work on in one go. Here it has one row per env, so every
                sum below is done for all the arms at the same time.
    Episode     One try: from the starting pose until the time runs out.
    Quaternion  Four numbers (x, y, z, w) that describe which way something is turned.
    Tilt        How far the ring is turned away from the way the goal asks for, as one angle.

Units
    Metres, radians and seconds. The report during training uses millimetres and degrees.
"""
from __future__ import annotations

import math

import numpy as np
import torch
from arm_model import MOUNT_H
from buzz_track import STICK
from make_goals import FILE

from isaaclab.envs.mdp.actions.actions_cfg import JointActionCfg
from isaaclab.envs.mdp.actions.joint_actions import JointAction
from isaaclab.managers import CommandTerm, CommandTermCfg, SceneEntityCfg
from isaaclab.markers import VisualizationMarkers, VisualizationMarkersCfg
from isaaclab.markers.config import FRAME_MARKER_CFG
from isaaclab.utils import configclass, replace
from isaaclab.utils.math import (
    axis_angle_from_quat,
    combine_frame_transforms,
    quat_apply,
    quat_conjugate,
    quat_mul,
    subtract_frame_transforms,
)


def load_goals(name: str) -> np.ndarray:
    """Read one table from the file that make_goals.py wrote.

    Args:
        name: "train_goals", "train_joints", "test_goals" or "test_joints".
    """
    if not FILE.exists():
        raise FileNotFoundError(f"{FILE} is missing. Run sim/make_goals.py first.")
    return np.load(FILE)[name]


# ----------------------------------------------------------------------------------------------------------------------
# Goals
# ----------------------------------------------------------------------------------------------------------------------
class RingGoal(CommandTerm):
    """Hands out goals and keeps track of how close each ring is. Isaac Lab calls this kind of part a "command"."""

    def __init__(self, cfg: RingGoalCfg, env):
        """Load the list of goals and find the arm's flange.

        Args:
            cfg: The settings, listed in RingGoalCfg below.
            env: The running environment.
        """
        super().__init__(cfg, env)
        self.robot = env.scene["robot"]
        self.flange = self.robot.body_names.index("flange")
        self.choices = torch.tensor(load_goals(f"{cfg.goal_set}_goals"), dtype=torch.float32, device=self.device)
        self.goal = self.choices[:1].repeat(self.num_envs, 1)           # the current goal of every env
        self.stick = torch.tensor([[0.0, 0.0, STICK]], device=self.device)
        for name in ("distance_mm", "tilt_deg", "at_goal"):
            self.metrics[name] = torch.zeros(self.num_envs, device=self.device)

    def ring_pose(self) -> tuple[torch.Tensor, torch.Tensor]:
        """Work out where the middle of each ring is and which way it is turned, seen from the arm's base."""
        data = self.robot.data
        position, turn = subtract_frame_transforms(
            data.root_link_pos_w.torch, data.root_link_quat_w.torch,
            data.body_link_pos_w.torch[:, self.flange], data.body_link_quat_w.torch[:, self.flange])
        return position + quat_apply(turn, self.stick), turn            # the ring sits at the end of the stick

    @property
    def command(self) -> torch.Tensor:
        """What is still missing to reach the goal: six numbers per env. This is what the policy sees.

        The first three say how far the ring must move (forward, left, up). The last three say how it must turn: their
        direction is the axis to turn around, and their size is the angle. All six are 0 when the ring is at the goal.
        """
        position, turn = self.ring_pose()
        return torch.cat([self.goal[:, :3] - position,
                          axis_angle_from_quat(quat_mul(self.goal[:, 3:], quat_conjugate(turn)))], dim=1)

    def distance_and_tilt(self) -> tuple[torch.Tensor, torch.Tensor]:
        """Return each ring's distance from its goal in metres, and its tilt in radians."""
        missing = self.command
        return missing[:, :3].norm(dim=1), missing[:, 3:].norm(dim=1)

    def at_goal(self) -> torch.Tensor:
        """Return True for each ring that is close enough to its goal, in both place and tilt."""
        distance, tilt = self.distance_and_tilt()
        return (distance < self.cfg.close_enough) & (tilt < self.cfg.straight_enough)

    def _update_metrics(self) -> None:
        """Note the current distance and tilt. The training report shows them as they were at the end of each try."""
        distance, tilt = self.distance_and_tilt()
        self.metrics["distance_mm"][:] = distance * 1000
        self.metrics["tilt_deg"][:] = torch.rad2deg(tilt)
        self.metrics["at_goal"][:] = self.at_goal().float()

    def _resample_command(self, env_ids) -> None:
        """Give some envs a new random goal from the list.

        Args:
            env_ids: Which envs need one.
        """
        count = len(self.goal[env_ids])
        self.goal[env_ids] = self.choices[torch.randint(len(self.choices), (count,), device=self.device)]

    def _update_command(self) -> None:
        """Goals stand still during a try, so there is nothing to do. A moving goal would be updated here."""

    def _set_debug_vis_impl(self, debug_vis: bool) -> None:
        """Create the small coloured arrows in the viewer that show each goal and each ring.

        Args:
            debug_vis: True to show them.
        """
        if debug_vis and not hasattr(self, "goal_arrows"):
            self.goal_arrows = VisualizationMarkers(self.cfg.goal_arrows)
            self.ring_arrows = VisualizationMarkers(self.cfg.ring_arrows)
        if hasattr(self, "goal_arrows"):
            self.goal_arrows.set_visibility(debug_vis)
            self.ring_arrows.set_visibility(debug_vis)

    def _debug_vis_callback(self, event) -> None:
        """Move the arrows to where the goals and rings are now. Called whenever the picture is redrawn."""
        if not self.robot.is_initialized:
            return
        base = self.robot.data.root_link_pos_w.torch, self.robot.data.root_link_quat_w.torch
        envs = self._env.scene._ALL_INDICES
        self.goal_arrows.visualize(*combine_frame_transforms(*base, self.goal[:, :3], self.goal[:, 3:]),
                                   environment_ids=envs)
        self.ring_arrows.visualize(*combine_frame_transforms(*base, *self.ring_pose()), environment_ids=envs)


def _arrows(name: str, size: float) -> VisualizationMarkersCfg:
    """Describe a set of three arrows (red, green, blue) for the viewer.

    Args:
        name: What to call them.
        size: Their size, relative to 1 metre.
    """
    arrows = replace(FRAME_MARKER_CFG, prim_path=f"/Visuals/Command/{name}")
    arrows.markers["frame"].scale = (size, size, size)
    return arrows


@configclass
class RingGoalCfg(CommandTermCfg):
    """The settings of RingGoal.

    Attributes:
        goal_set: "train" to practise, "test" to measure with goals the policy has never seen.
        close_enough: The ring counts as being at the goal when it is nearer than this...
        straight_enough: ...and tilted less than this.
        goal_arrows: The larger arrows, at the goal.
        ring_arrows: The smaller arrows, at the ring. When the two sets line up, the goal has been reached.
    """

    class_type: type = RingGoal
    resampling_time_range: tuple[float, float] = (1.0e9, 1.0e9)     # never change the goal in the middle of a try
    debug_vis: bool = True
    goal_set: str = "train"
    close_enough: float = 0.005
    straight_enough: float = math.radians(5)
    goal_arrows: VisualizationMarkersCfg = _arrows("goal", 0.06)
    ring_arrows: VisualizationMarkersCfg = _arrows("ring", 0.03)


# ----------------------------------------------------------------------------------------------------------------------
# Movements
# ----------------------------------------------------------------------------------------------------------------------
class SmallSteps(JointAction):
    """Turns the policy's six numbers into small changes of the angles the motors aim for.

    Each number is cut off at -1 and 1 and multiplied by the step size. The result is added to the angle the motor was
    already aiming for. This sets a top speed that the policy cannot break: step size x steps per second.

    Isaac Lab has a similar part (RelativeJointPositionAction), but it adds the step again on every tick of the physics
    clock, so its speed is not limited in this way.
    """

    def __init__(self, cfg: SmallStepsCfg, env):
        """Prepare a place to remember what each motor is aiming for.

        Args:
            cfg: The settings: which joints, and the step size ("scale").
            env: The running environment.
        """
        super().__init__(cfg, env)
        self._aim = torch.zeros(self.num_envs, self.action_dim, device=self.device)
        self._starting = torch.ones(self.num_envs, dtype=torch.bool, device=self.device)

    def angles_now(self) -> torch.Tensor:
        """Return the joint angles to begin a try from."""
        return self._asset.data.joint_pos.torch[:, self._joint_ids]

    def process_actions(self, actions: torch.Tensor) -> None:
        """Work out the new angles to aim for. Called once per decision, 30 times a second.

        Args:
            actions: The policy's six numbers for every env.
        """
        # At the start of a try, begin from where the arm is.
        self._aim = torch.where(self._starting[:, None], self.angles_now(), self._aim)
        self._starting[:] = False

        self._raw_actions[:] = actions
        limits = self._asset.data.joint_pos_limits.torch[:, self._joint_ids]
        self._aim = (self._aim + actions.clamp(-1.0, 1.0) * self._scale).clamp(limits[..., 0], limits[..., 1])
        self._processed_actions = self._aim

    def apply_actions(self) -> None:
        """Pass the angles on to the motors. Called on every tick of the physics clock, 120 times a second."""
        self._asset.set_joint_position_target_index(target=self._aim, joint_ids=self._joint_ids)

    def reset(self, env_ids=None) -> None:
        """Get ready for a new try.

        Args:
            env_ids: Which envs are starting again. None means all.
        """
        super().reset(env_ids)
        self._starting[slice(None) if env_ids is None else env_ids] = True


@configclass
class SmallStepsCfg(JointActionCfg):
    """The settings of SmallSteps. "scale" is the largest change per decision, in radians."""

    class_type: type = SmallSteps


# ----------------------------------------------------------------------------------------------------------------------
# Starting poses
# ----------------------------------------------------------------------------------------------------------------------
def start_at_random(env, env_ids, asset_cfg: SceneEntityCfg) -> None:
    """Put arms in random safe poses, standing still. The poses are the ones that reach the practice goals.

    Args:
        env: The running environment.
        env_ids: Which envs are starting a new try.
        asset_cfg: The arm and its joints.
    """
    if not hasattr(env, "ring_start_poses"):        # read the file only the first time
        env.ring_start_poses = torch.tensor(load_goals("train_joints"), dtype=torch.float32, device=env.device)
    robot = env.scene[asset_cfg.name]
    count = len(torch.arange(env.num_envs, device=env.device)[env_ids])
    angles = env.ring_start_poses[torch.randint(len(env.ring_start_poses), (count,), device=env.device)]
    robot.write_joint_position_to_sim_index(position=angles, joint_ids=asset_cfg.joint_ids, env_ids=env_ids)
    robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(angles), joint_ids=asset_cfg.joint_ids,
                                            env_ids=env_ids)


# ----------------------------------------------------------------------------------------------------------------------
# The parts of the score. Each returns one number per env. env_cfg.py decides how much each one counts.
# ----------------------------------------------------------------------------------------------------------------------
def ring_distance(env) -> torch.Tensor:
    """Distance from the ring to the goal, in metres. Useful from far away: it always shows which way is better."""
    return env.command_manager.get_term("ring_goal").distance_and_tilt()[0]


def ring_near(env, scale: float) -> torch.Tensor:
    """A bonus from 0 (far) to 1 (exactly at the goal) that rises steeply in the last stretch.

    The plain distance hardly changes over the last few millimetres. This bonus makes them worth the effort.

    Args:
        env: The running environment.
        scale: How far out the bonus starts to matter, in metres. At this distance it is worth about 0.24.
    """
    return 1 - torch.tanh(ring_distance(env) / scale)


def ring_tilt(env) -> torch.Tensor:
    """How far the ring is turned away from what the goal asks for, in radians."""
    return env.command_manager.get_term("ring_goal").distance_and_tilt()[1]


def ring_at_goal(env) -> torch.Tensor:
    """1 while the ring is at the goal, in both place and tilt, otherwise 0. Staying there keeps earning it."""
    return env.command_manager.get_term("ring_goal").at_goal().float()


def ring_too_low(env, height: float) -> torch.Tensor:
    """1 while the ring is about to touch the table, otherwise 0.

    The ring is only a picture in the simulator and would pass straight through the table, so this rule is needed.

    Args:
        env: The running environment.
        height: The lowest allowed height of the ring's middle above the table, in metres.
    """
    position, _ = env.command_manager.get_term("ring_goal").ring_pose()
    return (position[:, 2] + MOUNT_H < height).float()      # the table is MOUNT_H below the arm's underside
