"""Check of the ring task: do its goals, sums and movements work as intended?

What this program does
    It builds a few copies of the training world, puts the arms in known poses, and compares the task's answers with
    answers worked out separately. The physics clock never runs, and nothing is trained.

Why
    A mistake in the score or the goals does not stop training. The arm just learns the wrong thing, which could take
    hours to notice. This finds such mistakes in under a minute.

How to run it (PowerShell)
    cd C:\\dev\\IsaacLab
    uv run --locked python "<this repo>\\sim\\check_ring_task.py" --device cpu

How to read the result
    Every line should start with PASS, and the last line should say 0 failures.
"""
import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Check the ring task without training.")
add_launcher_args(parser)
args = parser.parse_args()

import math  # noqa: E402

import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import ring_task  # noqa: E402
import torch  # noqa: E402
from arm_model import MOUNT_H, part_poses  # noqa: E402
from buzz_track import STICK  # noqa: E402
from ring_task import parts  # noqa: E402
from ring_task.env_cfg import JOINTS, STEP, RingReachEnvCfg  # noqa: E402

COUNT = 16          # how many arms to check at once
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
        env: The training world, already built.
    """
    robot, term = env.scene["robot"], env.command_manager.get_term("ring_goal")
    ids = [robot.joint_names.index(name) for name in JOINTS]
    seen, _ = env.reset()
    report(seen["policy"].shape == (COUNT, 24), f"the policy sees 24 numbers per arm {tuple(seen['policy'].shape)}")
    report(env.action_manager.total_action_dim == 6, "the policy controls 6 numbers per arm")

    train = torch.tensor(parts.load_goals("train_joints"), dtype=torch.float32, device=env.device)
    angles = robot.data.joint_pos.torch[:, ids]
    report((angles[:, None] - train[None]).abs().amax(-1).min(dim=1).values.max() < 1e-4,
           "every arm starts in one of the saved safe poses")
    report(len(angles.unique(dim=0)) > COUNT // 2, "the arms start in different poses")

    def pose(q):
        """Put the arms in given joint angles, without running the physics clock."""
        robot.write_joint_position_to_sim_index(position=q, joint_ids=ids)
        robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(q), joint_ids=ids)
        env.sim.forward()
        robot.update(0.0)

    # The task's ring position against arm_model.py's.
    pose(train[:COUNT])
    ring, _ = term.ring_pose()
    own = [part_poses(q.cpu().numpy().astype(float))[-1] for q in train[:COUNT]]
    own = np.array([f[:3, 3] + STICK * f[:3, 2] for f in own])
    miss = np.abs(ring.cpu().numpy() - own).max() * 1000
    report(miss < 0.05, f"ring position agrees with arm_model.py (worst {miss:.4f} mm)")

    # An arm in the pose that belongs to its goal must have nothing left to do.
    for name in ("train", "test"):
        goals = torch.tensor(parts.load_goals(f"{name}_goals"), dtype=torch.float32, device=env.device)
        poses = torch.tensor(parts.load_goals(f"{name}_joints"), dtype=torch.float32, device=env.device)
        worst = [0.0, 0.0]
        for start in range(0, len(goals) - COUNT + 1, COUNT * 5):
            term.goal[:] = goals[start:start + COUNT]
            pose(poses[start:start + COUNT])
            distance, tilt = term.distance_and_tilt()
            worst = [max(worst[0], distance.max().item() * 1000), max(worst[1], math.degrees(tilt.max().item()))]
        report(worst[0] < 0.1 and worst[1] < 0.1,
               f"{name} goals are reached by their saved poses (worst {worst[0]:.3f} mm, {worst[1]:.3f} degrees)")
    report(bool(parts.ring_at_goal(env).all()) and parts.ring_near(env, 0.02).min() > 0.99, "full bonus at the goal")

    # Move the goal by a known amount and see whether the task notices.
    here, turn = term.ring_pose()
    term.goal[:, :3], term.goal[:, 3:] = here + torch.tensor([0.03, -0.04, 0.0], device=env.device), turn
    report(torch.allclose(term.command, torch.tensor([0.03, -0.04, 0, 0, 0, 0], device=env.device), atol=1e-3)
           and torch.allclose(parts.ring_distance(env), torch.tensor(0.05, device=env.device), atol=1e-4),
           "a goal 30 mm ahead and 40 mm to the right is seen as such, 50 mm away")
    report(not parts.ring_at_goal(env).any(), "no goal bonus from 50 mm away")
    quarter = torch.tensor([[0.0, 0.0, math.sin(math.pi / 8), math.cos(math.pi / 8)]], device=env.device)
    term.goal[:, :3], term.goal[:, 3:] = here, parts.quat_mul(quarter.repeat(COUNT, 1), turn)
    report(torch.allclose(term.command[:, 3:], torch.tensor([0, 0, math.pi / 4], device=env.device), atol=1e-3)
           and not parts.ring_at_goal(env).any(), "a goal turned 45 degrees to the left is seen as such, and is no success")

    height = here[:, 2] + MOUNT_H
    report(torch.equal(parts.ring_too_low(env, height.max().item() + 0.001), torch.ones_like(height))
           and not parts.ring_too_low(env, height.min().item() - 0.001).any(), "the table rule switches at the right height")

    # The movements: one step, a too large request, and the joint limits.
    action = env.action_manager.get_term("joints")
    env.action_manager.reset()
    before = robot.data.joint_pos.torch[:, ids].clone()
    action.process_actions(torch.full((COUNT, 6), 0.5, device=env.device))
    report(torch.allclose(action.processed_actions - before, torch.tensor(0.5 * STEP, device=env.device), atol=1e-5),
           "action 0.5 moves the aim by half a step, starting from the arm's real angles")
    action.process_actions(torch.full((COUNT, 6), -100.0, device=env.device))
    report(torch.allclose(action.processed_actions - before, torch.tensor(-0.5 * STEP, device=env.device), atol=1e-5),
           "a huge action still moves the aim by only one step")
    for _ in range(200):
        action.process_actions(torch.ones((COUNT, 6), device=env.device))
    limits = robot.data.joint_pos_limits.torch[:, ids]
    report((action.processed_actions <= limits[..., 1] + 1e-6).all(), "the aim stops at the joint limits")

    score = env.reward_manager.compute(dt=env.step_dt)
    report(torch.isfinite(score).all(), f"the score is a normal number (average {score.mean().item():.4f})")


def main() -> None:
    """Build the world, run the checks and shut everything down."""
    ring_task.register()
    cfg = RingReachEnvCfg()
    cfg.scene.num_envs = COUNT
    cfg.sim.device = args.device
    cfg.seed = 0
    with launch_simulation(cfg, args):
        env = gym.make(ring_task.TASK, cfg=cfg)
        check(env.unwrapped)
        env.close()
    print(f"SUMMARY: {failures} failure(s)")


if __name__ == "__main__":
    main()
