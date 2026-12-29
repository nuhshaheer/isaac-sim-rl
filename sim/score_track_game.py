"""Score a trained policy: how well does it play the buzz wire game on tracks it has never practised on?

What this program does
    1. Loads one or more saved policies (the model_*.pt files that training writes).
    2. Lets each one play every track of the chosen set 10 times, for 20 seconds. Nothing is learned here: the policy is
       frozen, and it always makes the movement it thinks is best, without the random trying-out used in training.
    3. Prints a table to compare them, and saves the numbers in a file next to the policy.

Why
    Training shows how well the arm does on the tracks it practises on. This shows whether it learned the skill.

How to run it (PowerShell)
    cd C:\\dev\\IsaacLab
    uv run --locked python "<this repo>\\sim\\score_track_game.py" <path to model_1499.pt> <another model, if you like>

    Add "--errors 1" to score the policies on arms with the errors of a real one (ring_task/arm_errors.py). Without it, the
    arms are perfect.

    Each policy plays with the ring size it learned with. "--hole 30" gives them all a ring with a 30 mm hole instead.

    It uses the validation tracks. "--track_set test" uses the final exam instead. Do that once, at the very end.

How to read the table
    hole         How wide the hole in the ring was, in mm. The track is 6 mm thick.
    clean        Share of tries without any touch in the whole 20 seconds. The most important number.
    there+back   Share of tries that reached the far end and came back before any touch.
    trips        Average number of ends reached per try.
    speed        Average speed of the ring along the track, in mm per second. We want about 40.
    gap          The typical (median) smallest space left between ring and track during a clean try, in mm.
    joints       The fastest any joint turned, in degrees per second. The real arm's limit is about 180.
    shaky        Share of the joint orders that go the opposite way from the order just before. A few percent is normal. Much
                 more means that the arm shakes. Compare it on perfect arms: there, nothing hides the shaking.
    arm hits     Number of tracks, of those checked, where a part of the arm itself (not the ring) came within 5 mm of the
                 track, a post or the base, or hit another part of the arm. Training does not look at this.
"""
import argparse
from pathlib import Path

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Score saved policies on tracks they have never practised on.")
parser.add_argument("policies", nargs="+", help="one or more model_*.pt files")
parser.add_argument("--track_set", default="validation", choices=("train", "validation", "test"))
parser.add_argument("--errors", type=float, default=0.0, help="size of the real-arm errors: 0 is a perfect arm, 1 is normal")
parser.add_argument("--hole", type=float, help="width of the ring's hole in mm, instead of the one each policy learned with")
parser.add_argument("--seconds", type=float, default=20.0, help="how long each try lasts")
add_launcher_args(parser)
args = parser.parse_args()

# Policies from before the real-arm errors were added (EXP-010 and earlier) learned with another kind of joint speed: the
# speed left at the end of a decision, not the average speed over it. They misread the new one and fail at once, so their
# scores would say nothing. The settings saved next to each policy show which kind it learned with.
for name in args.policies:
    settings = Path(name).parent / "params" / "env.yaml"
    if settings.exists() and "reported_speeds" not in settings.read_text(encoding="utf-8"):
        parser.error(f"{name} learned with the old kind of joint speed, so it cannot be scored with this version")

import importlib.metadata  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402

import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import ring_task  # noqa: E402
import torch  # noqa: E402
from buzz_track import arm_hits  # noqa: E402
from make_tracks import COUNTS  # noqa: E402
from ring_task.env_cfg import JOINTS  # noqa: E402
from ring_task.track_cfg import BuzzWireAgentCfg, BuzzWireEnvCfg  # noqa: E402
from ring_task.track_parts import TrackGame  # noqa: E402

from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg  # noqa: E402

FIRST_RING_MM = 50.0    # the ring of every policy from before the size became a setting (EXP-016 and earlier)
AT_THE_START_S = 0.25   # a touch within this time comes from the starting position: the policy has hardly moved yet
TINY_STEP = np.radians(0.05)    # smaller orders than this do not count when looking for shaking
TRIES = 10              # how often each track is played, each time starting slightly off-centre in a different way
LOOK_EVERY_S = 0.5      # how often to check the arm itself, in the first try on each track


class EveryTrack(TrackGame):
    """The same game, but the tracks are handed out in order, so that each one is played equally often."""

    def new_track(self, envs: torch.Tensor) -> torch.Tensor:
        """Give each env its own fixed track, starting at the right-hand end like the real game.

        Args:
            envs: The numbers of the envs.

        Returns:
            The joint angles that put each ring on its track.
        """
        super().new_track(envs)
        self.track[envs] = envs % len(self.lines)
        return self.plans[self.track[envs], 0]


def describe_touches(playing, time, tracks) -> str:
    """Say how many tries ended in a touch, when, and on which tracks. This helps to find out why.

    Args:
        playing: True for each try that never touched.
        time: How many seconds each try lasted until its first touch.
        tracks: How many different tracks there are. Try number k is played on track k % tracks.
    """
    lost = (~playing).nonzero().flatten()
    if not len(lost):
        return "  No try touched anything."
    when, count = time[lost], torch.bincount(lost % tracks, minlength=tracks)
    worst = ", ".join(f"{number} ({count[number]}x)" for number in count.topk(min(5, tracks)).indices.tolist() if count[number])
    return (f"  {len(lost)} tries touched, on {int((count > 0).sum())} tracks. First touch after {when.min():.1f} s, "
            f"half of them before {when.median():.1f} s, {int((when <= AT_THE_START_S).sum())} right at the start. "
            f"Most touches on track {worst}.")


def play(env, policy) -> dict:
    """Let a policy play every track, and work out its score.

    Args:
        env: The game.
        policy: The frozen policy: numbers seen go in, movements come out.

    Returns:
        The numbers for the table.
    """
    world = env.unwrapped
    game, robot = world.command_manager.get_term("track"), world.scene["robot"]
    ids = [robot.joint_names.index(name) for name in JOINTS]
    motors = world.action_manager.get_term("joints")
    torch.manual_seed(0)                        # the same starting positions for every policy, so the comparison is fair
    world.reset()
    seen = env.get_observations()

    # Where the tracks of the first tries really are. A new try after a touch would change this, so note it now.
    real_lines = game.errors.place_track(game.lines[game.track])[:len(game.lines)].cpu().numpy()
    playing = torch.ones(world.num_envs, dtype=torch.bool, device=world.device)    # False after the first touch
    trips, gap, path, time, fastest = (torch.zeros(world.num_envs, device=world.device) for _ in range(5))
    gap += 1.0
    poses = []
    aim = order = None                          # where the joints were told to go, and the latest change of that
    turned_back = orders = 0.0
    for step in range(round(args.seconds / world.step_dt)):
        before = game.last_along.clone()
        seen, _, ended, _ = env.step(policy(seen))
        playing &= ~ended.bool()                # after a touch the env starts a new try, which must not count
        trips = torch.where(playing, game.trips, trips)
        gap = torch.where(playing, game.least_gap, gap)
        path += torch.where(playing, (game.last_along - before).abs(), 0.0)
        time += playing * world.step_dt
        new_aim = motors._aim.clone()
        new_order = None if aim is None else new_aim - aim
        if order is not None:
            back = (new_order * order < 0) & (new_order.abs() > TINY_STEP) & (order.abs() > TINY_STEP)
            turned_back += back[playing].sum().item()
            orders += back[playing].numel()
        aim, order = new_aim, new_order
        speed = robot.data.joint_vel.torch[:, ids].abs().amax(dim=1)
        fastest = torch.where(playing, torch.maximum(fastest, speed), fastest)
        if step % round(LOOK_EVERY_S / world.step_dt) == 0:
            tracks = len(game.lines)
            poses.append((playing[:tracks].cpu().numpy(), robot.data.joint_pos.torch[:tracks, ids].cpu().numpy()))

    print(describe_touches(playing, time, len(game.lines)), flush=True)
    hits = 0
    for number, line in enumerate(real_lines):
        route = [angles[number].astype(float) for alive, angles in poses if alive[number]]
        hits += arm_hits(route, line)
    clean_gaps = gap[playing]
    return {
        "clean": playing.float().mean().item(),
        "there+back": (trips >= 2).float().mean().item(),
        "trips": trips.mean().item(),
        "speed": (path.sum() / time.sum().clamp(min=1e-6)).item() * 1000,
        "gap": clean_gaps.median().item() * 1000 if len(clean_gaps) else float("nan"),
        "joints": np.degrees(fastest.max().item()),
        "shaky": turned_back / max(orders, 1),
        "arm hits": hits,
    }


def label(file: Path) -> str:
    """Name a policy by its training run and its number, for example "exp014_stricter/model_399".

    Args:
        file: The policy's file. Its folder is named after the date, the time and the run.
    """
    return f"{file.resolve().parent.name.split('_', 2)[-1]}/{file.stem}"


def learned_hole(file: Path) -> float:
    """Look up the ring size that a policy learned with, in the settings saved next to it.

    Args:
        file: The policy's file.

    Returns:
        The width of the hole, in mm.
    """
    settings = file.parent / "params" / "env.yaml"
    found = re.search(r"^ +ring_hole_mm: (\S+)$", settings.read_text(encoding="utf-8"), re.M) if settings.exists() else None
    return float(found.group(1)) if found else FIRST_RING_MM


def main() -> None:
    """Build the game, score every policy, print the table and save the numbers."""
    cfg, agent = BuzzWireEnvCfg(), BuzzWireAgentCfg()
    # A policy only knows the pace it learned with. At another pace its steps and speeds mean something else.
    for name in args.policies:
        settings = Path(name).parent / "params" / "env.yaml"
        if settings.exists() and f"\ndecimation: {cfg.decimation}\n" not in settings.read_text(encoding="utf-8"):
            parser.error(f"{name} learned with another number of decisions a second, so it cannot be scored with this version")
    cfg.scene.num_envs = COUNTS[args.track_set] * TRIES
    cfg.commands.track.class_type = EveryTrack
    cfg.commands.track.track_set = args.track_set
    cfg.commands.track.start_anywhere = False
    cfg.commands.track.errors.size = args.errors
    cfg.episode_length_s = args.seconds + 5     # this program decides when to stop, not the game
    cfg.sim.device = agent.device = args.device
    cfg.seed = agent.seed = 0
    agent = handle_deprecated_rsl_rl_cfg(agent, importlib.metadata.version("rsl-rl-lib"))
    ring_task.register()

    scores = {}
    with launch_simulation(cfg, args):
        env = RslRlVecEnvWrapper(gym.make(ring_task.GAME, cfg=cfg), clip_actions=agent.clip_actions)
        runner = create_rsl_rl_runner(env, agent)
        with torch.inference_mode():
            for file in map(Path, args.policies):
                runner.load(str(file))
                hole = args.hole or learned_hole(file)
                env.unwrapped.command_manager.get_term("track").use_ring(hole)
                print(f"Playing with {label(file)} (the arm check at the end takes about a minute) ...", flush=True)
                scores[file] = {"ring_hole_mm": hole, **play(env, runner.get_inference_policy(device=args.device))}
        env.close()

    print(f"\n{COUNTS[args.track_set]} {args.track_set} tracks, {TRIES} tries each, {args.seconds:g} seconds per try, "
          f"real-arm errors: {args.errors:g}")
    wide = max(len(label(file)) for file in scores)
    print(f"{'policy':{wide}s}  hole  clean  there+back  trips  speed    gap  joints  shaky  arm hits")
    for file, s in scores.items():
        print(f"{label(file):{wide}s}  {s['ring_hole_mm']:4g} {s['clean']:6.1%}  {s['there+back']:10.1%}  "
              f"{s['trips']:5.1f}  {s['speed']:5.0f}  {s['gap']:5.1f}  "
              f"{s['joints']:6.0f}  {s['shaky']:5.1%}  {s['arm hits']:8d}")
        if args.seconds > 0:
            result = {"track_set": args.track_set, "tries_per_track": TRIES, "seconds": args.seconds, "errors": args.errors,
                      "seed": 0, **s}
            kind = f"errors{args.errors:g}_" if args.errors else ""
            kind += f"hole{s['ring_hole_mm']:g}_" if s["ring_hole_mm"] != learned_hole(file) else ""
            out = file.with_name(f"score_{args.track_set}_{kind}{file.stem}.json")
            out.write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
