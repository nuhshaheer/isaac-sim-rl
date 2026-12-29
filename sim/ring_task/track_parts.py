"""The working parts of the buzz wire game: the random tracks, the referee and the sums behind the score.

What this file does
    track_cfg.py is a list of settings. This file holds the code those settings switch on:
        ErrorSteps        the small-step movements, carried out by an imperfect arm (see arm_errors.py)
        TrackGame         gives each arm a track, and acts as the referee: how far along is the ring, does it touch the
                          track, has it reached the end? It also tells the policy what lies ahead.
        start_on_track    puts an arm on a new random track at the start of each try
        touched           ends a try when the ring touches the track or a post
        forward_speed and the functions after it: the separate parts of the score

How the referee sees a touch
    The simulator does not make the ring and track collide. The track is a row of points. For each point, the referee
    works out the distance to the ring's round wire, and subtracts the thickness of both. Nothing left means a touch.

What the policy knows, and what the referee knows
    The policy gets the arm's own readings and the planned place of the track. The referee gets the truth. On a perfect
    arm the two are the same. With the errors of arm_errors.py switched on, they differ by a few millimetres.

Words used below
    Env       One copy of the virtual world, with one arm. Every sum is done for all envs at the same time.
    Along     A place on the track, given as the distance from its right-hand end.
    Ahead     In the direction the arm is currently going. It swaps every time the ring reaches an end.
    Gap       The empty space between the ring's metal and the track's surface.
    Facing    How squarely the track passes through the ring: 1 is perfectly square, 0 is edge-on.

Units
    Metres, radians and seconds. The report during training uses millimetres.
"""
from __future__ import annotations

import numpy as np
import torch
from buzz_track import END_MARGIN, POST_R, RING_INNER_R, RING_WIRE_R, STICK, TABLE_Z, TRACK_R
from make_tracks import FILE

import isaaclab.sim as sim_utils
from isaaclab.envs.mdp.actions.actions_cfg import JointActionCfg
from isaaclab.managers import CommandTerm, CommandTermCfg, SceneEntityCfg
from isaaclab.markers import VisualizationMarkers, VisualizationMarkersCfg
from isaaclab.utils import configclass
from isaaclab.utils.math import quat_apply, quat_apply_inverse, subtract_frame_transforms

from .arm_errors import ArmErrors, ArmErrorsCfg
from .parts import SmallSteps

POST_POINTS = 20        # how many points describe each post
CLOSE_TO_END = 0.003    # the ring has reached an end when it is within 3 mm of the turning point


class TrackGame(CommandTerm):
    """Hands out tracks and referees the game. Isaac Lab calls this kind of part a "command"."""

    def __init__(self, cfg: TrackGameCfg, env):
        """Load the tracks and prepare the referee's notes.

        Args:
            cfg: The settings, listed in TrackGameCfg below.
            env: The running environment.
        """
        super().__init__(cfg, env)
        if not FILE.exists():
            raise FileNotFoundError(f"{FILE} is missing. Run sim/make_tracks.py first.")
        saved = np.load(FILE)

        def table(name):
            return torch.tensor(saved[f"{cfg.track_set}_{name}"], dtype=torch.float32, device=self.device)

        self.lines, self.headings = table("lines"), table("headings")
        self.lengths, self.plans = table("lengths"), table("plans")
        # The posts stand on the table, straight below both ends of the track.
        ends = self.lines[:, [0, -1]]
        up = torch.linspace(0, 1, POST_POINTS, device=self.device)[None, None, :]
        posts = ends[:, :, None].repeat(1, 1, POST_POINTS, 1)
        posts[..., 2] = TABLE_Z + (ends[..., 2:] - TABLE_Z) * up
        self.posts = posts.flatten(1, 2)

        self.robot = env.scene["robot"]
        self.flange = self.robot.body_names.index("flange")
        self.errors = ArmErrors(cfg.errors, env, self.robot, cfg.joint_names)
        self.stick = torch.tensor([[0.0, 0.0, STICK]], device=self.device)
        self.use_ring(cfg.ring_hole_mm)
        self.look = torch.tensor([cfg.look_ahead], device=self.device)

        # The referee's notes, one entry per env.
        def notes(value, kind=torch.float32):
            return torch.full((self.num_envs,), value, dtype=kind, device=self.device)

        self.track = notes(0, torch.long)       # which track it is playing on
        self.way = notes(1.0)                   # 1 when going from right to left, -1 when going back
        self.last_along = notes(0.0)            # where the ring was at the previous decision
        self.trips = notes(0.0)                 # how many times it has reached an end during this try
        self.least_gap = notes(1.0)             # the smallest gap so far in this try
        for name in ("trips", "touched", "smallest_gap_mm"):
            self.metrics[name] = notes(0.0)
        self.starting = notes(True, torch.bool)     # True until the referee has had its first look at a new try
        self._seen, self._seen_at = None, -1

    def use_ring(self, hole_mm: float) -> None:
        """Choose the size of the ring that the referee judges with. The middle of the ring stays in the same place.

        Args:
            hole_mm: How wide the hole in the ring is, in millimetres.
        """
        least, most = 2000 * TRACK_R, 2000 * RING_INNER_R       # the tracks were only checked with the largest ring
        if not least < hole_mm <= most:
            raise ValueError(f"the hole must be wider than the track ({least:g} mm) and at most {most:g} mm, not {hole_mm:g}")
        self.hole_r = hole_mm / 2000                    # half the width of the hole, in metres
        # How much space there is around a centred track, compared with the largest ring.
        self.room = (self.hole_r - TRACK_R) / (RING_INNER_R - TRACK_R)
        self._seen = None                               # anything seen with another ring no longer counts

    def new_track(self, envs: torch.Tensor) -> torch.Tensor:
        """Give some envs a new random track, and choose where on it and in which direction they start.

        Args:
            envs: The numbers of the envs.

        Returns:
            The joint angles that put each ring on its track.
        """
        count = len(envs)
        self.errors.draw(envs)
        self.track[envs] = torch.randint(len(self.lines), (count,), device=self.device)
        if self.cfg.start_anywhere:
            place = 0.05 + 0.9 * torch.rand(count, device=self.device)      # not right at an end: that would be a free trip
            self.way[envs] = torch.randint(0, 2, (count,), device=self.device) * 2.0 - 1.0
        else:
            place = torch.zeros(count, device=self.device)
            self.way[envs] = 1.0
        self.trips[envs] = 0.0
        self.least_gap[envs] = 1.0
        self.starting[envs] = True
        self._seen = None
        # The saved joint angles are for a limited number of places, so blend the two nearest ones.
        plan = self.plans[self.track[envs]]
        spot = place * (plan.shape[1] - 1)
        row = spot.long().clamp(max=plan.shape[1] - 2)
        pick = torch.arange(count, device=self.device)
        return torch.lerp(plan[pick, row], plan[pick, row + 1], (spot - row)[:, None])

    def ring_pose(self) -> tuple[torch.Tensor, torch.Tensor]:
        """Find where the middle of each ring really is and which way it is turned, seen from the arm's base."""
        data = self.robot.data
        position, turn = subtract_frame_transforms(
            data.root_link_pos_w.torch, data.root_link_quat_w.torch,
            data.body_link_pos_w.torch[:, self.flange], data.body_link_quat_w.torch[:, self.flange])
        return position + quat_apply(turn, self.stick), turn

    def _find_on_track(self, middle) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Find the place on the track that is closest to the middle of the ring.

        Args:
            middle: The middle of each ring.

        Returns:
            How far along the track it is, how far the ring's middle is from it, and the direction of the track there.
        """
        line, length = self.lines[self.track], self.lengths[self.track]
        every = torch.arange(self.num_envs, device=self.device)
        # Take the nearest point, then add the small step to the exact place beside it.
        nearest = (line - middle[:, None]).norm(dim=2).argmin(dim=1)
        direction = self.headings[self.track, nearest]
        rest = middle - line[every, nearest]
        beyond = (rest * direction).sum(dim=1)
        along = nearest * length / (line.shape[1] - 1) + beyond
        return along, (rest - beyond[:, None] * direction).norm(dim=1), direction

    def look_now(self) -> dict[str, torch.Tensor]:
        """Look at every ring and its track, and work out everything the referee needs to know.

        The answer is kept until the arms have moved, so asking several times costs nothing extra.

        Returns:
            along     where the ring is on the track
            believed_along  where the arm thinks it is, from its own readings
            off       distance from the ring's middle to the middle of the track
            gap       the space left between the ring and the track or a post, whichever is closer
            facing    how squarely the track passes through the ring, 0 to 1
            upright   1 when the stick is straight above the track, 0 when it points sideways
            touching  True if the ring touches something, or has come off the track
            arrived   True if the arm believes that the ring has reached the end it was heading for. On the real arm, too,
                      the program has to decide this from the arm's own readings.
        """
        if self._seen is not None and self._seen_at == self._env.common_step_counter:
            return self._seen
        middle, turn = self.errors.seen_from_track(*self.ring_pose())
        line, length = self.lines[self.track], self.lengths[self.track]
        along, off, direction = self._find_on_track(middle)
        believed_along = self._find_on_track(self.errors.believed_ring()[0])[0]

        gap = torch.minimum(self._wire_distance(line, middle, turn) - RING_WIRE_R - TRACK_R,
                            self._wire_distance(self.posts[self.track], middle, turn) - RING_WIRE_R - POST_R)
        through = quat_apply(turn, torch.tensor([[1.0, 0.0, 0.0]], device=self.device).expand(self.num_envs, 3))
        stick = quat_apply(turn, self.stick.expand(self.num_envs, 3)) / STICK
        margin = END_MARGIN + CLOSE_TO_END
        finish = torch.where(self.way > 0, believed_along >= length - margin, believed_along <= margin)
        # At the start of a try there is no earlier place to compare with, so the ring has not moved yet.
        self.last_along = torch.where(self.starting, along, self.last_along)
        self.starting[:] = False
        self._seen = {
            "along": along, "believed_along": believed_along, "off": off, "gap": gap,
            "facing": (through * direction).sum(dim=1).abs(),
            "upright": -stick[:, 2],
            # If the ring jumped right past the track in one step, the gap alone would not show it. Its middle would.
            "touching": (gap <= 0) | (off > self.hole_r),
            "arrived": finish,
        }
        self._seen_at = self._env.common_step_counter
        self.least_gap = torch.minimum(self.least_gap, gap)
        return self._seen

    def _wire_distance(self, points, middle, turn) -> torch.Tensor:
        """Find the smallest distance from a row of points to the circle that runs through the ring's wire.

        Seen from the ring, x points straight through the hole. So a point's distance to the circle follows from how far
        it is from the ring's flat side (x) and from its middle (y and z).

        Args:
            points: The points, seen from the arm's base.
            middle: The middle of each ring.
            turn: Which way each ring is turned.
        """
        seen = quat_apply_inverse(turn[:, None], points - middle[:, None])
        return torch.hypot(seen[..., 1:].norm(dim=2) - self.hole_r - RING_WIRE_R, seen[..., 0]).amin(dim=1)

    @property
    def command(self) -> torch.Tensor:
        """What the policy is told about the track: 18 numbers per env, all as seen from the ring.

        First, the positions of five places on the track: right at the ring, and 15, 30, 45 and 60 mm ahead. Near the end
        they all stop at the turning point, so the policy can see it coming. Then the direction to go in.
        All of it is what the arm believes: from its own readings, and with the track in its planned place.
        """
        now = self.look_now()
        middle, turn = self.errors.believed_ring()
        length = self.lengths[self.track][:, None]
        along = (now["believed_along"][:, None] + self.way[:, None] * self.look).clamp(min=END_MARGIN)
        spot = torch.minimum(along, length - END_MARGIN) / length * (self.lines.shape[1] - 1)
        row = spot.long().clamp(max=self.lines.shape[1] - 2)
        envs = self.track[:, None]
        places = torch.lerp(self.lines[envs, row], self.lines[envs, row + 1], (spot - row)[..., None])
        ahead = self.headings[self.track, row[:, 0]] * self.way[:, None]
        return torch.cat([quat_apply_inverse(turn[:, None], places - middle[:, None]).flatten(1),
                          quat_apply_inverse(turn, ahead)], dim=1)

    def forward_speed(self) -> torch.Tensor:
        """How fast the ring moved ahead along the track since the last decision. Negative means backwards."""
        return (self.look_now()["along"] - self.last_along) * self.way / self._env.step_dt

    def _update_metrics(self) -> None:
        """Nothing to do here: the numbers for the report are noted in keep_score, before a new try begins."""

    def keep_score(self) -> None:
        """Note the numbers for the training report, which shows them as they were at the end of each try."""
        now = self.look_now()
        self.metrics["trips"][:] = self.trips + now["arrived"].float()
        self.metrics["touched"][:] = now["touching"].float()
        self.metrics["smallest_gap_mm"][:] = self.least_gap * 1000

    def _resample_command(self, env_ids) -> None:
        """Nothing to do here: start_on_track has already handed out the new track."""

    def _update_command(self) -> None:
        """Get ready for the next decision: turn around at the ends, and remember where the ring is now."""
        now = self.look_now()
        self.trips += now["arrived"].float()
        self.way = torch.where(now["arrived"], -self.way, self.way)
        self.last_along[:] = now["along"]
        now["arrived"] = torch.zeros_like(now["arrived"])       # counted once; the other end is the new target

    def _set_debug_vis_impl(self, debug_vis: bool) -> None:
        """Prepare the pictures of the tracks for the viewer.

        Args:
            debug_vis: True to show them.
        """
        if debug_vis and not hasattr(self, "picture"):
            self.picture = VisualizationMarkers(self.cfg.picture)
        if hasattr(self, "picture"):
            self.picture.set_visibility(debug_vis)

    def _debug_vis_callback(self, event) -> None:
        """Draw every track as a string of copper beads, with two posts and a green ball at the end to go to."""
        if not self.robot.is_initialized:
            return
        beads, posts = self.lines[self.track][:, ::2], self.posts[self.track]
        ends = beads[:, [0, -1]]
        post_middles = posts.view(self.num_envs, 2, POST_POINTS, 3).mean(dim=2)
        target = torch.where(self.way[:, None] > 0, ends[:, 1], ends[:, 0])[:, None]
        places = torch.cat([beads, post_middles, target], dim=1)
        kinds = torch.tensor([0] * beads.shape[1] + [1, 1, 2], device=self.device)
        sizes = torch.ones_like(places)
        sizes[:, beads.shape[1]:-1, 2] = ends[..., 2] - TABLE_Z                 # stretch each post to the right height
        places = self.errors.place_track(places)                                # draw them where they really are
        places = places + self.robot.data.root_link_pos_w.torch[:, None]        # the bases are not turned, only moved
        envs = torch.arange(self.num_envs, device=self.device).repeat_interleave(places.shape[1])
        self.picture.visualize(translations=places.flatten(0, 1), scales=sizes.flatten(0, 1),
                               marker_indices=kinds.repeat(self.num_envs), environment_ids=envs)


def _paint(colour) -> sim_utils.PreviewSurfaceCfg:
    """Describe a colour to Isaac Lab, as red, green and blue parts from 0 to 1."""
    return sim_utils.PreviewSurfaceCfg(diffuse_color=colour)


@configclass
class TrackGameCfg(CommandTermCfg):
    """The settings of TrackGame.

    Attributes:
        track_set: "train" to learn, "validation" to compare policies and settings, "test" only for the final score.
        start_anywhere: True starts each try at a random place and in a random direction, so every part of a track gets
            practised from the first minute. False always starts at the right-hand end, like the real game.
        joint_names: The names of joints 1 to 6.
        errors: How imperfect the arm is. See arm_errors.py.
        ring_hole_mm: How wide the hole in the ring is: more than 6 (the track's thickness) and at most 50. To train with
            another size, add for example  env.commands.track.ring_hole_mm=30  to the end of the training command.
        look_ahead: How far ahead of the ring the policy is told about the track.
        picture: The beads, posts and ball that draw the track in the viewer.
    """

    class_type: type = TrackGame
    resampling_time_range: tuple[float, float] = (1.0e9, 1.0e9)
    debug_vis: bool = True
    track_set: str = "train"
    start_anywhere: bool = True
    joint_names: list[str] = [f"joint{i}" for i in range(1, 7)]
    errors: ArmErrorsCfg = ArmErrorsCfg()
    ring_hole_mm: float = 2000 * RING_INNER_R
    look_ahead: tuple[float, ...] = (0.0, 0.015, 0.030, 0.045, 0.060)
    picture: VisualizationMarkersCfg = VisualizationMarkersCfg(
        prim_path="/Visuals/Command/track",
        markers={
            "bead": sim_utils.SphereCfg(radius=TRACK_R, visual_material=_paint((0.85, 0.40, 0.15))),
            "post": sim_utils.CylinderCfg(radius=POST_R, height=1.0, visual_material=_paint((0.55, 0.28, 0.12))),
            "target": sim_utils.SphereCfg(radius=0.010, visual_material=_paint((0.10, 0.75, 0.25))),
        })


def _game(env) -> TrackGame:
    """Return the referee of this environment."""
    return env.command_manager.get_term("track")


# ----------------------------------------------------------------------------------------------------------------------
# What the policy sees and does, through the eyes and motors of an imperfect arm
# ----------------------------------------------------------------------------------------------------------------------
def reported_angles(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """The joint angles as the arm reports them, relative to the normal pose.

    Args:
        env: The running environment.
        asset_cfg: The arm and its joints.
    """
    return _game(env).errors.angles() - env.scene[asset_cfg.name].data.default_joint_pos.torch[:, asset_cfg.joint_ids]


def reported_speeds(env) -> torch.Tensor:
    """The joint speeds, worked out from the last two reported angles."""
    return _game(env).errors.speeds()


class ErrorSteps(SmallSteps):
    """Small steps, carried out by an imperfect arm: its joints stay a little behind."""

    def angles_now(self) -> torch.Tensor:
        """Return the joint angles to begin a try from: the ones the arm was sent to for its starting position.

        Not the reported ones. Those already contain what the joints stay behind, so going on from them would make the arm move at
        the first order, even if that order is to stand still.
        """
        return _game(self._env).errors.first_order

    def apply_actions(self) -> None:
        """Pass the angles on to the motors, with their errors. Called 120 times a second."""
        target = _game(self._env).errors.real_target(self._aim)
        self._asset.set_joint_position_target_index(target=target, joint_ids=self._joint_ids)


@configclass
class ErrorStepsCfg(JointActionCfg):
    """The settings of ErrorSteps. "scale" is the largest change per decision, in radians."""

    class_type: type = ErrorSteps


# ----------------------------------------------------------------------------------------------------------------------
# The start and the end of a try
# ----------------------------------------------------------------------------------------------------------------------
def start_on_track(env, env_ids, asset_cfg: SceneEntityCfg, wobble: float) -> None:
    """Start new tries: new random tracks, with the ring already around the track and the arm standing still.

    Args:
        env: The running environment.
        env_ids: Which envs are starting a new try.
        asset_cfg: The arm and its joints.
        wobble: Turn every joint by a random angle up to this size, so the ring does not start perfectly centred. This is
            for the 50 mm ring. A smaller ring gets less, in step with the space around the track. Otherwise it would
            often start with a touch, which says nothing about how well the arm plays.
    """
    envs = torch.arange(env.num_envs, device=env.device)[env_ids]
    angles = _game(env).new_track(envs)
    angles = angles + wobble * _game(env).room * (2 * torch.rand_like(angles) - 1)
    angles = _game(env).errors.start(angles, envs)          # an imperfect arm does not start exactly where it was sent
    robot = env.scene[asset_cfg.name]
    robot.write_joint_position_to_sim_index(position=angles, joint_ids=asset_cfg.joint_ids, env_ids=envs.int())
    robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(angles), joint_ids=asset_cfg.joint_ids,
                                            env_ids=envs.int())


def touched(env) -> torch.Tensor:
    """End the try when the ring touches the track or a post, or has come off the track. The buzzer would sound."""
    game = _game(env)
    game.keep_score()
    return game.look_now()["touching"]


# ----------------------------------------------------------------------------------------------------------------------
# The parts of the score. Each returns one number per env. track_cfg.py decides how much each one counts.
# ----------------------------------------------------------------------------------------------------------------------
def forward_speed(env, full_speed: float) -> torch.Tensor:
    """Points for moving ahead along the track: 1 at full speed or faster, negative when moving backwards.

    Going faster than full speed earns nothing extra here, and too_fast below makes it cost points.

    Args:
        env: The running environment.
        full_speed: The speed that earns the full point, in metres per second.
    """
    return (_game(env).forward_speed() / full_speed).clamp(max=1.0)


def too_fast(env, full_speed: float) -> torch.Tensor:
    """0 up to full speed, 1 at twice full speed, 2 at three times, and so on.

    Without this, rushing would pay: a faster arm reaches the ends, and collects their bonus, more often.

    Args:
        env: The running environment.
        full_speed: The highest speed that costs nothing, in metres per second.
    """
    return (_game(env).forward_speed() / full_speed - 1).clamp(min=0.0)


def reached_end(env) -> torch.Tensor:
    """1 at the moment the ring reaches the end it was heading for, otherwise 0."""
    return _game(env).look_now()["arrived"].float()


def off_centre(env) -> torch.Tensor:
    """0 when the track runs through the middle of the ring, rising to 1 at the edge of the hole."""
    return (_game(env).look_now()["off"] / _game(env).hole_r).clamp(max=1.0).square()


def not_square(env) -> torch.Tensor:
    """0 when the ring faces straight along the track, 1 when it is edge-on."""
    return 1 - _game(env).look_now()["facing"]


def leaning(env) -> torch.Tensor:
    """0 when the stick points straight down, 1 when it is sideways. It stops the arm from swinging around the track."""
    return 1 - _game(env).look_now()["upright"]


# ----------------------------------------------------------------------------------------------------------------------
# Changing the rules during training
# ----------------------------------------------------------------------------------------------------------------------
def stricter(env, env_ids, names: tuple[str, ...], strict: float, start: int, end: int) -> float:
    """Move the weights of some penalties bit by bit from their first value to a stricter one.

    Args:
        env: The running environment.
        env_ids: Which envs are starting a new try. Not used: the rules are the same for all.
        names: The parts of the score to change.
        strict: The weight at the end.
        start: The decision, counted from the start of training, at which the weights begin to change.
        end: The decision at which they reach the strict value.

    Returns:
        How far the change has got, from 0 to 1, for the training report.
    """
    if not hasattr(env, "first_weights"):
        env.first_weights = {}
    for name in names:                          # remember each gentle weight the first time
        env.first_weights.setdefault(name, env.reward_manager.get_term_cfg(name).weight)
    done = min(max((env.common_step_counter - start) / (end - start), 0.0), 1.0)
    for name in names:
        env.reward_manager.get_term_cfg(name).weight = (1 - done) * env.first_weights[name] + done * strict
    return done
