"""Ring task: the games in which the arm learns to use its ring.

What this folder is
    Three training tasks for the same arm:
        MyCobot-Buzz-Wire          The game, with a perfect arm. Carry the ring along a random track and back.
        MyCobot-Buzz-Wire-Errors   The same game, with arms that have the small errors of a real one.
        MyCobot-Ring-Reach         A warm-up without a track. Bring the ring to a random place and hold it there.

How training works, in short
    Thousands of copies of the arm practise at the same time. 20 times a second, each copy
        1. sees some numbers (observations): its joint angles, and where the track goes next
        2. chooses six small joint movements (actions)
        3. gets a score (reward): higher when the ring moves along the track, much lower when it touches
    The "policy" is the program that turns 1 into 2. It is a small neural network. It begins by moving at random, and
    training slowly changes it so that the scores go up.

What each file does
    __init__.py      This file. Tells Isaac Lab that the tasks exist.
    track_cfg.py     The game's settings: what the policy sees, the score, and when a try ends.
    track_parts.py   The game's working parts: the random tracks and the referee.
    track_env.py     The game's world. It draws the ring in the chosen size.
    arm_errors.py    The errors of a real arm: what they are and how large.
    env_cfg.py       The warm-up's settings, and the virtual world that both tasks share.
    parts.py         The warm-up's working parts, and the small-step movements that both tasks share.
    agent_cfg.py     The settings of the learning method (PPO).

    ../make_goals.py, ../make_tracks.py            Make the random goals and tracks. Run each once before training.
    ../check_ring_task.py, ../check_track_game.py  Check the sums without training anything.

How to start training (PowerShell)
    cd C:\\dev\\IsaacLab
    $env:PYTHONPATH = "<this repo>\\sim"        # tells Python where to find this folder; needed once per window
    uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire
    To train with a smaller ring, for example with a 30 mm hole, add at the end:  env.commands.track.ring_hole_mm=30
"""
import sys

import gymnasium as gym

TASK = "MyCobot-Ring-Reach"
GAME = "MyCobot-Buzz-Wire"
GAME_WITH_ERRORS = "MyCobot-Buzz-Wire-Errors"


def register() -> list[str]:
    """Add our tasks to Isaac Lab's list of tasks. Isaac Lab calls this because of --external_callback.

    Returns:
        The words typed after the command, unchanged. Isaac Lab needs them back to read any extra settings.
    """
    # Isaac Lab's own training loop runs our settings. For the game, track_env.py adds the ring of the chosen size.
    plain, game = "isaaclab.envs:ManagerBasedRLEnv", f"{__name__}.track_env:BuzzWireEnv"
    for task, loop, world, agent in (
            (TASK, plain, "env_cfg:RingReachEnvCfg", "agent_cfg:RingReachAgentCfg"),
            (GAME, game, "track_cfg:BuzzWireEnvCfg", "track_cfg:BuzzWireAgentCfg"),
            (GAME_WITH_ERRORS, game, "track_cfg:BuzzWireErrorsEnvCfg", "track_cfg:BuzzWireAgentCfg")):
        if task not in gym.registry:
            gym.register(
                id=task,
                entry_point=loop,
                disable_env_checker=True,
                kwargs={
                    "env_cfg_entry_point": f"{__name__}.{world}",
                    "rsl_rl_cfg_entry_point": f"{__name__}.{agent}",
                    "default_agent": "rsl_rl",
                },
            )
    return sys.argv[1:]
