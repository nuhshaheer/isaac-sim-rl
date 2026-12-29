"""The settings of the buzz wire game: random tracks, forward and back, without touching.

What the arm has to do
    Every try, the arm gets a random track with its ring already around it. It must carry the ring to one end, then back
    to the other, and so on until 20 seconds are over. If the ring touches the track, the try is over at once.
    Nobody tells it how to move its joints. It finds that out from the score.

What this file does
    The world, the arm, the small-step movements and the timing of the physics are the same as in env_cfg.py. Only the
    lists that are different are written here. The code behind them is in track_parts.py ("game" below).

Where to change things
    How the arm is scored      RewardsCfg, and StricterCfg for how the score changes during training
    What the policy can see    ObservationsCfg
    How wild the tracks are    make_tracks.py (run it again afterwards)
    How long a try lasts       BuzzWireEnvCfg, episode_length_s
    How imperfect the arm is   ArmErrorsCfg in arm_errors.py
    How wide the ring is       ring_hole_mm of TrackGameCfg in track_parts.py, or in the training command

Two versions, for a fair comparison
    BuzzWireEnvCfg is a perfect arm. BuzzWireErrorsEnvCfg has the errors of a real arm. Nothing else is different.
"""
import isaaclab.envs.mdp as mdp
from isaaclab.managers import CurriculumTermCfg, EventTermCfg, ObservationGroupCfg, ObservationTermCfg, RewardTermCfg
from isaaclab.managers import TerminationTermCfg
from isaaclab.utils import configclass

from . import track_parts as game
from .agent_cfg import RingReachAgentCfg
from .env_cfg import ARM, JOINTS, STEP, RingReachEnvCfg

FULL_SPEED = 0.040      # the speed we want along the track: 40 mm per second
ROUND = 24              # decisions per training round (num_steps_per_env in agent_cfg.py)


@configclass
class CommandsCfg:
    """What the arm is asked to do: play the game on the track it is given."""

    track = game.TrackGameCfg()


@configclass
class ActionsCfg:
    """What the policy controls: a small change to each of the six joint angles, as in the warm-up."""

    joints = game.ErrorStepsCfg(asset_name="robot", joint_names=JOINTS, preserve_order=True, scale=STEP)


@configclass
class ObservationsCfg:
    """What the policy sees: 36 numbers. There is no camera."""

    @configclass
    class PolicyCfg(ObservationGroupCfg):
        """The numbers, in this order.

        Attributes:
            joint_angles: The six joint angles as the arm reports them, relative to the normal pose.
            joint_speeds: How fast the six joints are turning, from the last two reports.
            track_ahead: Where the track goes next, as seen from the ring: five places (15 numbers) and a direction (3).
            last_action: The six numbers the policy chose last time.
        """

        joint_angles = ObservationTermCfg(func=game.reported_angles, params={"asset_cfg": ARM})
        joint_speeds = ObservationTermCfg(func=game.reported_speeds)
        track_ahead = ObservationTermCfg(func=mdp.generated_commands, params={"command_name": "track"})
        last_action = ObservationTermCfg(func=mdp.last_action)

        def __post_init__(self):
            """Join the four groups of numbers into one row."""
            self.concatenate_terms = True

    policy: PolicyCfg = PolicyCfg()


@configclass
class EventsCfg:
    """What happens at the start of each try: a new random track."""

    start = EventTermCfg(func=game.start_on_track, mode="reset", params={"asset_cfg": ARM, "wobble": 0.02})


@configclass
class RewardsCfg:
    """The score. At every decision, each part is multiplied by its weight and by 1/20 s, and they are added up.

    So a weight is worth that many points per second. For things that last only one decision (reaching an end, a touch),
    divide the weight by 20 to get the points: reaching an end is worth 1 point and a touch costs 5. (With 30 decisions a
    second, until EXP-015, the weights were 30 and -150 for the same points.)

    Attributes:
        forward: Moving ahead along the track. This is the main way to earn points.
        too_fast: A penalty for going faster than full speed, so that rushing never pays. Gets stricter, see StricterCfg.
        reached_end: A small bonus for getting to an end.
        touch: The penalty for touching. The try also ends, so all further points are lost.
        off_centre: A penalty for letting the track drift away from the middle of the ring.
        not_square: A penalty for turning the ring edge-on to the track. Gets stricter too.
        leaning: A small penalty for swinging the stick sideways.
        jerky: A penalty for changing the movement suddenly. It starts small and gets 20 times stricter, so that shaking
            never pays.
        effort: A small penalty for large movements.
    """

    forward = RewardTermCfg(func=game.forward_speed, weight=2.0, params={"full_speed": FULL_SPEED})
    too_fast = RewardTermCfg(func=game.too_fast, weight=-0.5, params={"full_speed": FULL_SPEED})
    reached_end = RewardTermCfg(func=game.reached_end, weight=20.0)
    touch = RewardTermCfg(func=mdp.is_terminated, weight=-100.0)
    off_centre = RewardTermCfg(func=game.off_centre, weight=-1.0)
    not_square = RewardTermCfg(func=game.not_square, weight=-0.5)
    leaning = RewardTermCfg(func=game.leaning, weight=-0.2)
    jerky = RewardTermCfg(func=mdp.action_rate_l2, weight=-0.01)
    effort = RewardTermCfg(func=mdp.action_l2, weight=-0.005)


@configclass
class StricterCfg:
    """Gentle rules for a beginner, strict rules later. Isaac Lab calls this a "curriculum".

    Attributes:
        stricter: Raises the penalties for going too fast and for a ring that is not square.
        smoother: Raises the penalty for jerky movements. Until EXP-020 it stayed at -0.01, and the policies for small rings
            learned to shake. Shaking on a tight arm then cost at most 0.06 points per second, against 2 for moving
            ahead. Now it costs about 0.7 to 1.1, and smooth movement still costs less than 0.01 (measured with
            EXP-016 to EXP-019, without physics).

    A beginner makes jerky movements, and many of those are too fast. With the strict penalty from the start, playing cost
    more points than touching the wire and stopping (EXP-012). So the two penalties start at the weights in RewardsCfg,
    and move bit by bit to the strict weight between training rounds 150 and 300. The penalty for jerky movements does the same.
    """

    stricter = CurriculumTermCfg(func=game.stricter, params={
        "names": ("too_fast", "not_square"), "strict": -2.0, "start": 150 * ROUND, "end": 300 * ROUND})
    smoother = CurriculumTermCfg(func=game.stricter, params={
        "names": ("jerky",), "strict": -0.2, "start": 150 * ROUND, "end": 300 * ROUND})


@configclass
class TerminationsCfg:
    """When a try ends: at a touch, or when the time is up."""

    touch = TerminationTermCfg(func=game.touched)
    time_out = TerminationTermCfg(func=mdp.time_out, time_out=True)


@configclass
class BuzzWireEnvCfg(RingReachEnvCfg):
    """The whole game. Everything not listed here comes from RingReachEnvCfg."""

    commands: CommandsCfg = CommandsCfg()
    actions: ActionsCfg = ActionsCfg()
    observations: ObservationsCfg = ObservationsCfg()
    events: EventsCfg = EventsCfg()
    rewards: RewardsCfg = RewardsCfg()
    terminations: TerminationsCfg = TerminationsCfg()
    curriculum: StricterCfg = StricterCfg()

    def __post_init__(self):
        """Keep the timing and physics of the warm-up task, but make a try longer."""
        super().__post_init__()
        self.episode_length_s = 20.0


@configclass
class BuzzWireErrorsEnvCfg(BuzzWireEnvCfg):
    """The same game, played by arms that are as imperfect as the real one."""

    def __post_init__(self):
        """Switch the errors on. A quarter of the arms is tight, a quarter in between, and half as loose as the real one."""
        super().__post_init__()
        self.commands.track.errors.size = 1.0
        self.commands.track.errors.tight_arms = 0.25


@configclass
class BuzzWireAgentCfg(RingReachAgentCfg):
    """The learning method: the same as in agent_cfg.py, with larger networks, because there is more to work out."""

    max_iterations = 1500
    experiment_name = "mycobot_buzz_wire"

    def __post_init__(self):
        """Give both networks two layers of 128 cells."""
        self.actor.hidden_dims = [128, 128]
        self.critic.hidden_dims = [128, 128]
