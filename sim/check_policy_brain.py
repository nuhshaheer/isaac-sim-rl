"""Check the policy's brain for the real arm: does it see and decide exactly the same as in Isaac Lab?

What this program does
    It lets a policy play the buzz wire game in the simulator for a few seconds, on several tracks and with the errors of a
    real arm. At every decision it gives the same joint readings to hardware/mycobot/policy_brain.py, and compares:
        - the 36 numbers that the policy sees
        - the six numbers that it chooses
        - the angles that the motors are sent to
        - when the ring reaches an end and turns around

Why
    policy_brain.py does the sums again without Isaac Lab. A small mistake there would make the real arm move strangely, and
    nobody would know why. Here a mistake shows up as a difference between two numbers.

    One kind of difference is not a mistake. The track is a row of 128 points, and the policy is told the track's direction at the
    last point passed. When the ring is exactly at a point, rounding decides whether that point counts as passed. Those few
    decisions are counted, but not compared.

How to run it (PowerShell). It takes under a minute, learns nothing and saves nothing.
    cd C:\\dev\\IsaacLab
    uv run --locked python "<this repo>\\sim\\check_policy_brain.py" <path to model_999.pt>
"""
import argparse
import sys
from pathlib import Path

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Compare the real arm's brain with Isaac Lab.")
parser.add_argument("policy", type=Path, help="a model_*.pt file")
add_launcher_args(parser)
args = parser.parse_args()

import importlib.metadata  # noqa: E402

import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import ring_task  # noqa: E402
import torch  # noqa: E402
from arm_model import REPO  # noqa: E402
from pack_policy import add_track, read_policy  # noqa: E402
from ring_task.track_cfg import BuzzWireAgentCfg, BuzzWireEnvCfg  # noqa: E402

from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg  # noqa: E402

sys.path.insert(0, str(REPO / "hardware/mycobot"))
from policy_brain import Brain  # noqa: E402

ARMS = 12               # how many arms play at the same time, each on its own track
DECISIONS = 400         # 20 seconds: long enough to reach both ends
ALLOWED = 2e-3          # Isaac Lab uses less exact numbers than numpy, so tiny differences are normal
AT_A_POINT = 5e-4       # this close to a point of the track, rounding decides (1 is the distance between two points)


def at_a_point(brain: Brain, reading: np.ndarray) -> bool:
    """Check whether the ring is so close to a point of the track that rounding decides if it has passed it.

    Args:
        brain: The brain that is about to decide.
        reading: The six joint angles as the arm reports them.
    """
    spot = brain.on_track(brain.ring(reading)[0])[0] / brain.length * (len(brain.line) - 1)
    return abs(spot - round(spot)) < AT_A_POINT


def main() -> None:
    """Play, compare, and print PASS or FAIL for each kind of number."""
    cfg, agent = BuzzWireEnvCfg(), BuzzWireAgentCfg()
    cfg.scene.num_envs = ARMS
    cfg.commands.track.track_set = "validation"
    cfg.commands.track.start_anywhere = False
    cfg.commands.track.errors.size = 1.0
    cfg.episode_length_s = 60.0
    cfg.sim.device = agent.device = args.device
    cfg.seed = agent.seed = 0
    agent = handle_deprecated_rsl_rl_cfg(agent, importlib.metadata.version("rsl-rl-lib"))
    ring_task.register()
    policy_parts = read_policy(args.policy)
    worst = dict.fromkeys(("what it sees", "what it chooses", "where it aims (radians)"), 0.0)
    compared = skipped = trips = wrong_turns = 0
    with launch_simulation(cfg, args):
        env = RslRlVecEnvWrapper(gym.make(ring_task.GAME, cfg=cfg), clip_actions=agent.clip_actions)
        world = env.unwrapped
        runner = create_rsl_rl_runner(env, agent)
        runner.load(str(args.policy))
        policy = runner.get_inference_policy(device=args.device)
        game, motors = world.command_manager.get_term("track"), world.action_manager.get_term("joints")
        game.use_ring(policy_parts["learned_hole_mm"])
        with torch.inference_mode():
            world.reset()
            seen = env.get_observations()
            tracks = [[table[number].cpu().numpy() for table in (game.lines, game.headings, game.lengths, game.plans)]
                      for number in game.track]
            brains = [Brain(add_track(policy_parts, "", *track)) for track in tracks]
            for brain, aim in zip(brains, game.errors.first_order.cpu().numpy()):
                brain.begin(aim)
            playing = np.ones(ARMS, dtype=bool)             # False after a touch: then Isaac Lab starts another track
            for _step in range(DECISIONS):
                readings = game.errors.angles().cpu().numpy().astype(float)
                numbers, ways = seen["policy"].cpu().numpy().copy(), game.way.cpu().numpy().copy()
                action = policy(seen)
                seen, _, ended, _ = env.step(action)
                aims = motors._aim.cpu().numpy()
                # After a touch the aim already belongs to the next try, so leave that arm out from here on.
                playing &= ~ended.cpu().numpy().astype(bool)
                for arm in np.flatnonzero(playing):
                    brain = brains[arm]
                    aim = brain.decide(readings[arm])
                    wrong_turns += int(brain.way != ways[arm])
                    if at_a_point(brain, readings[arm]):    # go on from Isaac Lab's answer, so that this has no after-effects
                        brain.action, brain.aim = action[arm].cpu().numpy().astype(float), aims[arm].astype(float)
                        skipped += 1
                        continue
                    for name, mine, theirs in zip(worst, (brain.seen, brain.action, aim),
                                                  (numbers[arm], action[arm].cpu().numpy(), aims[arm])):
                        worst[name] = max(worst[name], float(np.abs(mine - theirs).max()))
                    compared += 1
            trips = sum(brain.trips for brain in brains)
        env.close()
    print(f"\n{compared} decisions compared, on {ARMS} tracks, with {trips} ends reached. "
          f"{skipped} more were left out, because the ring was exactly at a point of the track")
    good = [compared > ARMS * DECISIONS / 2 and skipped < compared / 100, trips >= ARMS, wrong_turns == 0]
    print(f"{'PASS' if good[0] and good[1] else 'FAIL'}: enough was compared")
    print(f"{'PASS' if good[2] else 'FAIL'}: it turns around at the same moment ({wrong_turns} differences)")
    for name, difference in worst.items():
        good.append(difference < ALLOWED)
        print(f"{'PASS' if good[-1] else 'FAIL'}: {name}: largest difference {difference:.6f} (allowed {ALLOWED})")
    sys.exit(0 if all(good) else 1)


if __name__ == "__main__":
    main()
