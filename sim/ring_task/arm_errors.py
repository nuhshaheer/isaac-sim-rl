"""Real-arm errors: make the simulated arm as imperfect as the real one.

What this file does
    At the start of every try, each arm gets its own random mix of small errors:
        Motor offset     each joint stops a little away from where it was told to go
        Reading offset   each joint reports an angle that is always a little wrong
        Reading noise    every reading also jumps around a tiny bit
        Delay            the readings arrive a moment late
        Motor strength   the motors are weaker or stronger, and slower or quicker, than we think
        Misplaced track  the track is not exactly where the arm was told it is

Why
    A policy that only knows a perfect arm may fail on a real one. If it has practised with thousands of different
    imperfect arms, the real arm is hopefully just one more. This is called domain randomization.

The important rule: the policy only knows what the real arm would know
    It is never told the errors. It works out where its ring is from its own readings, and it believes that the track is
    where the design says. The referee uses the true positions.

Where the numbers come from
    Only the motor offset is measured: arm B stopped up to 0.9 degrees from its targets (2026-12-16 and 2026-12-26). All
    the others are guesses, to be replaced once the real arm has been measured.

Units
    Metres, radians and seconds, except where a name ends in "deg" (degrees).
"""
from __future__ import annotations

import math

import numpy as np
import torch
from arm_model import JOINT_FRAMES
from buzz_track import STICK

from isaaclab.utils import configclass
from isaaclab.utils.math import quat_apply, quat_from_matrix, quat_mul


@configclass
class ArmErrorsCfg:
    """How large the errors may be. Each try gets random values up to these sizes.

    Attributes:
        size: Turns all the errors up or down together. 0 is a perfect arm, 1 uses the sizes below.
        motor_offset_deg: How far from its target a joint may stop. Measured on arm B.
        reading_offset_deg: How wrong a joint's reported angle may be, for the whole try. A guess.
        reading_noise_deg: How much each single reading may jump around. A guess.
        delay: How many decisions late the readings may be (one decision is 1/30 s). A guess.
        stiffness: The motors' strength compared with the normal value, from weakest to strongest. A guess.
        damping: The motors' sluggishness compared with the normal value. A guess.
        track_shift: How far the track may be from its planned place, in x and in y. A guess at placing it by hand.
        track_lift: The same for its height. A guess.
        track_turn_deg: How far the track may be turned around the arm. A guess.
    """

    size: float = 0.0
    motor_offset_deg: float = 0.9
    reading_offset_deg: float = 0.5
    reading_noise_deg: float = 0.1
    delay: int = 2
    stiffness: tuple[float, float] = (0.3, 1.2)
    damping: tuple[float, float] = (0.7, 3.0)
    track_shift: float = 0.003
    track_lift: float = 0.002
    track_turn_deg: float = 1.0


class ArmErrors:
    """Holds the errors of every arm, and shows the world as the arm sees it."""

    def __init__(self, cfg: ArmErrorsCfg, env, robot, joint_names: list[str]):
        """Start with perfect arms. draw() hands out the errors.

        Args:
            cfg: How large the errors may be.
            env: The running environment.
            robot: The simulated arm.
            joint_names: The names of joints 1 to 6, in that order.
        """
        self.cfg, self.env, self.robot = cfg, env, robot
        self.count, self.device = env.num_envs, env.device
        self.ids = torch.tensor([robot.joint_names.index(name) for name in joint_names], device=self.device)
        # Where each joint sits on the part before it: a shift, and a turn written as a quaternion.
        frames = torch.tensor(np.array(JOINT_FRAMES), dtype=torch.float32, device=self.device)
        self.joint_places, self.joint_turns = frames[:, :3, 3], quat_from_matrix(frames[:, :3, :3])

        def table(*shape):
            return torch.zeros(self.count, *shape, device=self.device)

        self.motor_offset, self.reading_offset = table(6), table(6)
        self.first_order = table(6)                                     # the angles each arm was sent to for its start
        self.shift, self.turn = table(3), table()                       # where the track really is
        self.delay = torch.zeros(self.count, dtype=torch.long, device=self.device)
        self.past = table(cfg.delay + 2, 6)                             # the latest readings, newest first
        self.fresh = torch.ones(self.count, dtype=torch.bool, device=self.device)   # just started a new try
        self.any_fresh, self.read_at = True, -1
        self.motors_vary = False                                        # True once any motor was given another strength
        self.normal_stiffness = robot.data.joint_stiffness.torch[:, self.ids].clone()
        self.normal_damping = robot.data.joint_damping.torch[:, self.ids].clone()

    def draw(self, envs: torch.Tensor) -> None:
        """Give some arms a new random mix of errors.

        Args:
            envs: The numbers of the envs that are starting a new try.
        """
        cfg, count = self.cfg, len(envs)

        def either_way(limit, *shape):
            """Random numbers between -limit and +limit, scaled by the overall size."""
            return cfg.size * limit * (2 * torch.rand(count, *shape, device=self.device) - 1)

        def factor(low, high):
            """Random factors between low and high. At size 0 they are all 1."""
            return 1 + cfg.size * (low + (high - low) * torch.rand(count, 6, device=self.device) - 1)

        self.motor_offset[envs] = either_way(math.radians(cfg.motor_offset_deg), 6)
        self.reading_offset[envs] = either_way(math.radians(cfg.reading_offset_deg), 6)
        self.shift[envs] = either_way(1.0, 3) * torch.tensor([cfg.track_shift, cfg.track_shift, cfg.track_lift],
                                                             device=self.device)
        self.turn[envs] = either_way(math.radians(cfg.track_turn_deg))
        late = cfg.size * (cfg.delay + 1) * torch.rand(count, device=self.device)
        self.delay[envs] = late.long().clamp(max=cfg.delay)
        # Changing a motor makes the simulator redo a lot of preparation. Perfect arms never need it, so skip it for them.
        self.motors_vary = self.motors_vary or cfg.size > 0
        if self.motors_vary:
            self.robot.write_joint_stiffness_to_sim_index(
                stiffness=self.normal_stiffness[envs] * factor(*cfg.stiffness), joint_ids=self.ids, env_ids=envs)
            self.robot.write_joint_damping_to_sim_index(
                damping=self.normal_damping[envs] * factor(*cfg.damping), joint_ids=self.ids, env_ids=envs)
        self.fresh[envs] = True
        self.any_fresh = True

    # ------------------------------------------------------------------------------------------------------------------
    # What the arm is told, and what it does with its orders
    # ------------------------------------------------------------------------------------------------------------------
    def _take_reading(self) -> None:
        """Read every joint once per decision, with the errors added, and remember the last few readings."""
        new_decision = self.read_at != self.env.common_step_counter
        if not new_decision and not self.any_fresh:
            return
        noise = self.cfg.size * math.radians(self.cfg.reading_noise_deg)
        angles = self.robot.data.joint_pos.torch[:, self.ids] + self.reading_offset
        angles = angles + noise * (2 * torch.rand_like(angles) - 1)
        if new_decision:
            self.past = torch.cat([angles[:, None], self.past[:, :-1]], dim=1)
            self.read_at = self.env.common_step_counter
        # At the start of a try there are no earlier readings, so pretend that the arm has always been here.
        self.past = torch.where(self.fresh[:, None, None], angles[:, None], self.past)
        self.fresh[:] = False
        self.any_fresh = False

    def _reading(self, back: int) -> torch.Tensor:
        """Return the reading that has arrived by now, or an earlier one.

        Args:
            back: 0 for the latest that has arrived, 1 for the one before it.
        """
        self._take_reading()
        return self.past[torch.arange(self.count, device=self.device), self.delay + back]

    def angles(self) -> torch.Tensor:
        """The joint angles as the arm reports them."""
        return self._reading(0)

    def speeds(self) -> torch.Tensor:
        """The joint speeds as they follow from the last two readings. The real arm can be read in the same way."""
        return (self._reading(0) - self._reading(1)) / self.env.step_dt

    def real_target(self, aim: torch.Tensor, envs=slice(None)) -> torch.Tensor:
        """Work out where the joints really end up when they are told to go somewhere.

        Args:
            aim: The angles that the joints are told to go to, one row for each arm in envs.
            envs: The numbers of the envs that the rows belong to. Leave it out for all of them.
        """
        return aim - self.reading_offset[envs] + self.motor_offset[envs]

    def believed_ring(self) -> tuple[torch.Tensor, torch.Tensor]:
        """Work out where the arm thinks its ring is, from the reported angles. The real arm must do the same sum.

        This is arm_model.part_poses for all arms at once: start at the base, and let each joint turn all that follows.
        It uses quaternions, not matrix multiplication (@). Isaac Lab's training command multiplies matrices in a faster but
        less exact way (TF32), which made the turns so inexact that they came out as NaN, "not a number" (EXP-011).

        Returns:
            The middle of each ring, and which way it is turned (a quaternion).
        """
        angles = self.angles()
        half, zero = 0.5 * angles, torch.zeros_like(angles)
        spins = torch.stack([zero, zero, half.sin(), half.cos()], dim=2)        # every joint turns around its own z
        place = torch.zeros(self.count, 3, device=self.device)
        turn = torch.tensor([[0.0, 0.0, 0.0, 1.0]], device=self.device).repeat(self.count, 1)       # not turned
        for joint in range(6):
            place = place + quat_apply(turn, self.joint_places[joint].expand(self.count, 3))
            turn = quat_mul(quat_mul(turn, self.joint_turns[joint].expand(self.count, 4)), spins[:, joint])
        turn = turn / turn.norm(dim=1, keepdim=True)
        stick = torch.tensor([[0.0, 0.0, STICK]], device=self.device).expand(self.count, 3)
        return place + quat_apply(turn, stick), turn

    # ------------------------------------------------------------------------------------------------------------------
    # The misplaced track
    # ------------------------------------------------------------------------------------------------------------------
    def _spin_flat(self, points: torch.Tensor, way: float) -> torch.Tensor:
        """Turn points around the arm by the track's turning error.

        Args:
            points: One or more points per env.
            way: 1 to apply the error, -1 to undo it.
        """
        shape = (self.count,) + (1,) * (points.dim() - 2)
        c, s = self.turn.cos().view(shape), way * self.turn.sin().view(shape)
        x, y, z = points.unbind(-1)
        return torch.stack([c * x - s * y, s * x + c * y, z], dim=-1)

    def place_track(self, points: torch.Tensor) -> torch.Tensor:
        """Move points of the planned tracks to where the tracks really are.

        Args:
            points: A row of points per env, as planned.
        """
        return self._spin_flat(points, 1.0) + self.shift[:, None]

    def seen_from_track(self, middle: torch.Tensor, turn: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Describe true ring positions relative to the misplaced tracks, as if the tracks were where they should be.

        Moving thousands of rings is less work than moving thousands of tracks, and gives the same distances.

        Args:
            middle: The true middle of each ring.
            turn: Which way each ring is really turned.
        """
        half = -0.5 * self.turn
        undo = torch.stack([torch.zeros_like(half), torch.zeros_like(half), half.sin(), half.cos()], dim=1)
        return self._spin_flat(middle - self.shift, -1.0), quat_mul(undo, turn)
