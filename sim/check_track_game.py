"""Check of the buzz wire game: does the referee judge correctly, and are the tracks playable?

What this program does
    It builds a few copies of the game and moves the arms by hand to known places: along the track, off the track, and
    past the ends. It compares the referee's answers with answers worked out separately. The physics clock never runs, and
    nothing is trained.

Why
    If the referee is wrong, the arm learns to win the wrong game.

How to run it (PowerShell)
    cd C:\\dev\\IsaacLab
    uv run --locked python "<this repo>\\sim\\check_track_game.py" --device cpu

How to read the result
    Every line should start with PASS, and the last line should say 0 failures.
"""
import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Check the buzz wire game without training.")
parser.add_argument("--track_set", default="test", choices=("test", "validation"), help="which 100 tracks to check")
add_launcher_args(parser)
args = parser.parse_args()

import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import ring_task  # noqa: E402
import torch  # noqa: E402
from arm_model import part_poses  # noqa: E402
from buzz_track import END_MARGIN, STICK, ring_gap, ring_points  # noqa: E402
from ring_task import track_parts as parts  # noqa: E402
from ring_task.env_cfg import JOINTS  # noqa: E402
from ring_task.track_cfg import BuzzWireEnvCfg, BuzzWireErrorsEnvCfg  # noqa: E402

COUNT = 100         # one arm for each track of the chosen set
failures = 0


def report(ok, text: str) -> None:
    """Print one result and count it if it failed.

    Args:
        ok: Whether the check passed.
        text: What was checked.
    """
    global failures
    failures += not ok
    print("PASS:" if ok else "FAIL:", text)


def check(env) -> None:
    """Run all the checks.

    Args:
        env: The game, already built, using the chosen tracks.
    """
    robot, game = env.scene["robot"], env.command_manager.get_term("track")
    ids = [robot.joint_names.index(name) for name in JOINTS]
    seen, _ = env.reset()
    report(seen["policy"].shape == (COUNT, 36), f"the policy sees 36 numbers per arm {tuple(seen['policy'].shape)}")
    now = game.look_now()
    report(not now["touching"].any() and now["gap"].min() > 0.003,
           f"no ring touches at the start (smallest gap {now['gap'].min() * 1000:.1f} mm)")
    report(len(game.track.unique()) > COUNT // 3 and set(game.way.tolist()) == {-1.0, 1.0},
           "the arms get different tracks and both directions")
    report((now["along"] - game.last_along).abs().max() < 1e-6, "the first decision starts from the ring's real place")
    points = [env.reward_manager.get_term_cfg(name).weight * env.step_dt for name in ("reached_end", "touch")]
    report(np.isclose(env.step_dt, 1 / 20) and np.allclose(points, (1, -5)),
           f"the policy decides 20 times a second, an end is worth {points[0]:.2f} points and a touch {points[1]:.2f}")

    def pose(q) -> dict:
        """Put the arms in given joint angles as if one decision had passed, and ask the referee."""
        robot.write_joint_position_to_sim_index(position=q, joint_ids=ids)
        robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(q), joint_ids=ids)
        env.common_step_counter += 1
        return game.look_now()

    def fresh(way) -> None:
        """Give arm number k track number k, with all notes cleared."""
        game.new_track(torch.arange(COUNT, device=env.device))
        game.track[:] = torch.arange(COUNT, device=env.device)
        game.way[:] = way

    # The gap against buzz_track.py's own sum, with rings that are off-centre and tilted.
    fresh(1.0)
    q = game.plans[:, 20] + 0.04 * (2 * torch.rand(COUNT, 6, device=env.device) - 1)
    gap = pose(q)["gap"].cpu().numpy()
    fine = [np.c_[[np.interp(np.linspace(0, 127, 1500), np.arange(128), line[:, k]) for k in range(3)]].T
            for line in game.lines.cpu().numpy()]
    own = np.array([ring_gap(part_poses(a)[-1], line) for a, line in zip(q.cpu().numpy().astype(float), fine)])
    worst = np.abs(gap - own).max() * 1000
    report(worst < 0.5, f"the gap agrees with buzz_track.py (from {own.min() * 1000:.1f} to {own.max() * 1000:.1f} mm; "
                        f"largest difference {worst:.2f} mm)")

    # Carry every ring along its whole track and back by hand.
    fresh(1.0)
    pose(game.plans[:, 0])
    touches, bonus, moved, turned_early, gaps = 0, 0.0, torch.zeros(COUNT, device=env.device), False, []
    rows = [*np.linspace(0, 40, 161), *np.linspace(40, 0, 161)]
    for n, spot in enumerate(rows):
        row = min(int(spot), 39)
        now = pose(torch.lerp(game.plans[:, row], game.plans[:, row + 1], spot - row))
        touches += int(parts.touched(env).sum())
        gaps.append(now["gap"].min().item())
        bonus += parts.reached_end(env)
        moved += game.forward_speed() * env.step_dt
        if n == 80:                             # halfway there, look at what the policy is told
            told = game.command
            ahead = told[:, :15].view(COUNT, 5, 3)
            turned_early = bool((game.way != 1).any())
            report(ahead[:, 0].norm(dim=1).max() < 0.003 and torch.allclose(
                ahead[:, 2].norm(dim=1), torch.tensor(0.030, device=env.device), atol=0.003),
                "the policy is told where the track is at the ring and 30 mm ahead")
            report((ahead[:, 2] * told[:, 15:]).sum(dim=1).min() > 0.015, "the direction to go in points ahead")
        game._update_command()
    way = game.lengths - 2 * END_MARGIN
    report(touches == 0, f"a ring carried along all {COUNT} tracks and back never touches "
                         f"(smallest gap {min(gaps) * 1000:.1f} mm)")
    report(not turned_early and (game.trips == 2).all(),
           "every trip to an end is counted, and only once")
    report(torch.allclose(bonus, game.trips), "the bonus for reaching an end is paid once per trip")
    report((moved / (2 * way) - 1).abs().max() < 0.05, "the distance moved ahead adds up to the track there and back")

    # Other ring sizes: the same rings, off-centre and tilted, and then carried along every track by hand.
    lines = [np.c_[[np.interp(np.linspace(0, 127, 1500), np.arange(128), line[:, k]) for k in range(3)]].T
             for line in game.lines.cpu().numpy()]
    for hole in (40, 30, 20, 10):
        game.use_ring(hole)
        fresh(1.0)
        # Less off-centre for a small ring, as at the start of a try, so that most rings are still around their track.
        q = game.plans[:, 20] + 0.04 * game.room * (2 * torch.rand(COUNT, 6, device=env.device) - 1)
        gap = pose(q)["gap"].cpu().numpy()
        ring = ring_points(hole / 2000)
        own = np.array([ring_gap(part_poses(a)[-1], line, ring) for a, line in zip(q.cpu().numpy().astype(float), lines)])
        worst = np.abs(gap - own).max() * 1000
        report(worst < 0.5, f"{hole} mm hole: the gap agrees with buzz_track.py (from {own.min() * 1000:.1f} to "
                            f"{own.max() * 1000:.1f} mm; largest difference {worst:.2f} mm)")
        middle = pose(game.plans[:, 20])["gap"].mean().item() * 1000
        report(abs(middle - (hole - 6) / 2) < 0.6, f"{hole} mm hole: a centred ring has {middle:.1f} mm of space all round")
        fresh(1.0)
        least = min(pose(torch.lerp(game.plans[:, int(spot)], game.plans[:, int(spot) + 1], spot % 1))["gap"].min().item()
                    for spot in np.linspace(0, 39.99, 161))
        report(least > 0, f"{hole} mm hole: a ring carried along all {COUNT} tracks never touches "
                          f"(smallest gap {least * 1000:.1f} mm)")
        env.reset()
        now = game.look_now()
        report(not now["touching"].any(), f"{hole} mm hole: no ring of a perfect arm touches at the start "
                                          f"(smallest gap {now['gap'].min() * 1000:.1f} mm)")
    for wrong in (6, 60):
        try:
            game.use_ring(wrong)
            report(False, f"a hole of {wrong} mm is refused")
        except ValueError:
            report(True, f"a hole of {wrong} mm is refused")
    game.use_ring(env.cfg.commands.track.ring_hole_mm)
    drawn = np.asarray(env.cfg.scene.ring.spawn.mesh.vertices)
    drawn = drawn[drawn[:, 2] > STICK]              # the half of the ring that is away from the stick
    width = 2000 * np.hypot(drawn[:, 1], drawn[:, 2] - STICK).min()
    report(abs(width - env.cfg.commands.track.ring_hole_mm) < 0.5, f"the ring in the picture has a hole of {width:.1f} mm")

    # Moving backwards must cost points, and standing still must earn none.
    fresh(-1.0)
    pose(game.plans[:, 20])
    game._update_command()
    pose(game.plans[:, 20])
    still = parts.forward_speed(env, 0.04)
    pose(game.plans[:, 21])
    report(still.abs().max() < 1e-3 and parts.forward_speed(env, 0.04).max() < 0, "standing still earns 0, going back costs")

    # Would rushing pay? Compare the points per second for one trip at different speeds, using the real weights.
    def income(speed):
        weights = {name: env.reward_manager.get_term_cfg(name).weight for name in ("forward", "too_fast", "reached_end")}
        ratio = speed / 0.040
        trip_time = way.mean().item() / speed
        return (weights["forward"] * min(ratio, 1) + weights["too_fast"] * max(ratio - 1, 0)
                + weights["reached_end"] * env.step_dt / trip_time)

    # The penalties start gentle and become strict during training. Check the beginning, halfway and the end.
    rules, now_at = env.cfg.curriculum.stricter.params, env.common_step_counter
    for when, step, weight in (("first", 0, -0.5), ("halfway", (rules["start"] + rules["end"]) // 2, -1.25),
                               ("last", rules["end"] + 1, -2.0)):
        env.common_step_counter = step
        parts.stricter(env, None, **rules)
        weights = [env.reward_manager.get_term_cfg(name).weight for name in rules["names"]]
        report(np.allclose(weights, weight), f"the {when} weights of {' and '.join(rules['names'])} are {weight}")
        incomes = {mm: income(mm / 1000) for mm in (10, 20, 40, 60, 80, 160, 300)}
        report(max(incomes, key=incomes.get) == 40, f"with the {when} weights 40 mm/s earns the most points per second: "
               + ", ".join(f"{mm} mm/s {value:.2f}" for mm, value in incomes.items()))
    rules = env.cfg.curriculum.smoother.params
    for when, step, weight in (("first", 0, -0.01), ("halfway", (rules["start"] + rules["end"]) // 2, -0.105),
                               ("last", rules["end"] + 1, -0.2)):
        env.common_step_counter = step
        parts.stricter(env, None, **rules)
        report(np.isclose(env.reward_manager.get_term_cfg("jerky").weight, weight)
               and np.isclose(env.reward_manager.get_term_cfg("too_fast").weight, -2.0),
               f"the {when} weight of jerky is {weight}, and the other penalties stay as they were")
    env.common_step_counter = now_at
    fresh(1.0)
    pose(game.plans[:, 20])
    game._update_command()
    game.last_along -= 0.080 * env.step_dt         # as if the ring had just moved ahead at 80 mm/s
    report(torch.allclose(parts.too_fast(env, 0.040), torch.tensor(1.0, device=env.device), atol=1e-2)
           and torch.allclose(parts.forward_speed(env, 0.040), torch.tensor(1.0, device=env.device), atol=1e-2),
           "at 80 mm/s the speed penalty is 1 and the forward points stay at 1")

    # Move the arms far away: every ring has left its track.
    fresh(1.0)
    away = game.plans[:, 20].clone()
    away[:, 1] += 0.5
    report(pose(away)["touching"].all(), "a ring pulled off its track counts as a touch")
    # Turn joint 1 bit by bit from a post's side until something is hit: the gap must reach 0 before the ring escapes.
    fresh(1.0)
    first = torch.full((COUNT,), float("nan"), device=env.device)
    for k in range(60):
        q = game.plans[:, 0].clone()
        q[:, 0] -= 0.005 * k
        now = pose(q)
        first = torch.where(first.isnan() & now["touching"], now["gap"], first)
    report(not first.isnan().any(), "a ring pushed past the end hits the post")

    # ------------------------------------------------------------------------------------------------------------------
    # The real-arm errors
    # ------------------------------------------------------------------------------------------------------------------
    errors = game.errors
    fresh(1.0)
    now = pose(game.plans[:, 20])
    believed, real = errors.believed_ring(), game.ring_pose()
    same_way = (believed[1] * real[1]).sum(dim=1).abs().min()
    report(torch.allclose(believed[0], real[0], atol=1e-5) and same_way > 1 - 1e-5
           and torch.allclose(errors.angles(), game.plans[:, 20], atol=1e-6), "a perfect arm believes the truth")
    # Isaac Lab's training command switches on a faster, less exact way of multiplying (TF32). It only exists on the GPU.
    torch.backends.cuda.matmul.allow_tf32 = True
    rough = errors.believed_ring()
    told = env.observation_manager.compute()["policy"]
    torch.backends.cuda.matmul.allow_tf32 = False
    report(torch.allclose(rough[0], real[0], atol=1e-5) and torch.isfinite(told).all(),
           "it still does with the less exact multiplication of the training command (run with --device cuda:0 to test this)")

    errors.cfg.size = 1.0
    fresh(1.0)
    degrees = [torch.rad2deg(x).abs().max().item() for x in (errors.behind, errors.reading_offset, errors.turn)]
    report(errors.behind.min() >= np.radians(0.4999) and 0.85 < degrees[0] <= 0.9001 and 0.45 < degrees[1] <= 0.5 and 0.9 < degrees[2] <= 1.0
           and 0.0025 < errors.shift[:, :2].abs().max() <= 0.003 and set(errors.delay.tolist()) == {1, 2, 3},
           "the errors have the intended sizes, and differ from arm to arm")
    # The mix of tight and loose arms in training: a quarter tight, a quarter in between, half as measured on the real arm.
    sizes = [cfg().commands.track.errors.tight_arms for cfg in (BuzzWireEnvCfg, BuzzWireErrorsEnvCfg)]
    errors.cfg.tight_arms = sizes[1]
    drawn = []
    for _ in range(40):
        errors.draw(torch.arange(COUNT, device=env.device))
        drawn.append(torch.rad2deg(errors.behind).clone())
    drawn = torch.cat(drawn)
    tight, average = (drawn == 0).all(dim=1).float().mean().item(), drawn.mean().item()
    # A quarter at 0, a quarter halfway on average, and half at 1 make 0.625 times the normal average of 0.7 degrees.
    report(sizes == [0.0, 0.25] and abs(tight - 0.25) < 0.03 and abs(average - 0.625 * 0.7) < 0.02 and drawn.max() <= 0.9001,
           f"in training {tight:.0%} of the arms are tight, and the joints stay {average:.3f} degrees behind on average "
           "(intended: 25% and 0.438); the scoring program keeps all arms as loose as the real one")
    errors.cfg.tight_arms = sizes[0]
    fresh(1.0)
    strength = robot.data.joint_stiffness.torch[:, ids]
    report(29 < strength.min() < 45 and 110 < strength.max() < 121,
           f"the motors' strength varies in the simulator ({strength.min():.0f} to {strength.max():.0f}, normally 100)")

    q = game.plans[:, 20]
    now = pose(q)
    moved_lines = errors.place_track(game.lines).cpu().numpy()
    fine = [np.c_[[np.interp(np.linspace(0, 127, 1500), np.arange(128), line[:, k]) for k in range(3)]].T
            for line in moved_lines]
    own = np.array([ring_gap(part_poses(a)[-1], line) for a, line in zip(q.cpu().numpy().astype(float), fine)])
    miss = np.abs(now["gap"].cpu().numpy() - own).max() * 1000
    report(miss < 0.5, f"the referee judges with the misplaced track (largest difference {miss:.2f} mm)")
    wrong = (errors.angles() - q - errors.reading_offset).abs().max().item()
    report(wrong <= np.radians(0.101), "the arm reports its angles with the offset and noise, and nothing more")
    own = np.array([(lambda f: f[:3, 3] + STICK * f[:3, 2])(part_poses(a)[-1])
                    for a in errors.angles().cpu().numpy().astype(float)])
    miss = np.abs(errors.believed_ring()[0].cpu().numpy() - own).max() * 1000
    away = (errors.believed_ring()[0] - game.ring_pose()[0]).norm(dim=1).max().item() * 1000
    report(miss < 0.01, f"the believed ring place follows from the reported angles (up to {away:.1f} mm from the truth)")

    # The delay: move every joint by a known amount per decision, and see which decision the report belongs to.
    for k in range(1, 5):
        pose(q + 0.05 * k)
        told = errors.angles()
    behind = ((q + 0.05 * 4 + errors.reading_offset - told) / 0.05).mean(dim=1).round().long()
    report(torch.equal(behind, errors.delay), "the reports arrive late by the chosen number of decisions")
    report(torch.allclose(errors.speeds(), torch.tensor(0.05 / env.step_dt, device=env.device), atol=0.11),
           "the reported speeds are right, apart from the noise")
    steps = env.action_manager.get_term("joints")

    def order(angles) -> torch.Tensor:
        """Order all joints to some angles, and return where the motors go, as the arm would report it."""
        steps._aim[:] = angles
        steps.apply_actions()
        return robot.data.joint_pos_target.torch[:, ids] + errors.reading_offset

    order(q - 0.1)
    from_below = order(q)
    order(q + 0.1)
    from_above = order(q)
    report(torch.allclose(from_below, q - errors.behind, atol=1e-5) and torch.allclose(from_above, q + errors.behind, atol=1e-5),
           "every joint stops short of its target, on the side it comes from")
    report(torch.allclose(order(q + errors.behind), from_above, atol=1e-5), "a joint does not notice a very small order to turn back")

    # During a game only a few arms start again at a time. The others must not notice.
    fresh(1.0)
    pose(q)
    few = torch.tensor([3, 41, 77], device=env.device)
    others = torch.ones(COUNT, dtype=torch.bool, device=env.device)
    others[few] = False

    def notes() -> dict:
        """Copy everything that belongs to one try of one arm."""
        return {"track": game.track.clone(), "way": game.way.clone(), "behind": errors.behind.clone(), "held": errors.held.clone(),
                "reading offset": errors.reading_offset.clone(), "shift": errors.shift.clone(),
                "delay": errors.delay.clone(), "readings": errors.past.clone(), "aim": steps._aim.clone(),
                "angles": robot.data.joint_pos.torch[:, ids].clone(),
                "strength": robot.data.joint_stiffness.torch[:, ids].clone()}

    stay = torch.zeros(COUNT, 6, device=env.device)
    steps.process_actions(stay)                 # an arm chooses its aim at the first decision of a try
    before = notes()
    env._reset_idx(few)
    steps.process_actions(stay)
    errors.angles()                             # take the first reading of the new try, as the game does
    after = notes()
    report(all(torch.equal(before[name][others], after[name][others]) for name in before),
           "when 3 arms start again, nothing changes for the other 97")
    report(all((before[name][few] != after[name][few]).any(dim=1).all()
               for name in ("behind", "held", "reading offset", "shift", "readings", "aim", "angles", "strength")),
           "those 3 arms get new errors and a new starting position")
    steps.apply_actions()
    jump = (robot.data.joint_pos_target.torch[:, ids] - after["angles"])[few].abs().max().item()
    report(jump < 1e-5, "an order to stand still does not make those 3 arms jump")

    errors.cfg.size = 0.0
    fresh(1.0)
    pose(game.plans[:, 20])
    report(torch.allclose(robot.data.joint_stiffness.torch[:, ids], torch.tensor(100.0, device=env.device))
           and errors.shift.abs().max() == 0, "switching the errors off gives a perfect arm again")

    for part in env.reward_manager.active_terms:
        value = env.reward_manager.get_term_cfg(part)
        report(torch.isfinite(value.func(env, **value.params)).all(), f"score part '{part}' gives normal numbers")


def main() -> None:
    """Build the game, run the checks and shut everything down."""
    ring_task.register()
    cfg = BuzzWireEnvCfg()
    cfg.scene.num_envs = COUNT
    cfg.commands.track.track_set = args.track_set
    cfg.sim.device = args.device
    cfg.seed = 0
    with launch_simulation(cfg, args):
        env = gym.make(ring_task.GAME, cfg=cfg)
        check(env.unwrapped)
        env.close()
    print(f"SUMMARY: {failures} failure(s)")


if __name__ == "__main__":
    main()
