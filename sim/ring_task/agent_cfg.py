"""The settings of the learning method.

What this file does
    The method is called PPO (Proximal Policy Optimization). It repeats one cycle, called an iteration:
        1. Let every arm act for a short while with the current policy, and record what happened and how it scored.
        2. Change the policy a little, so that actions that scored better than expected become more likely.
    "A little" is the key idea: a big change after one lucky try could ruin what was already learned.

    Two small neural networks are trained. The actor is the policy: it chooses the movements. The critic only helps during
    training: it predicts the score to expect, so that "better than expected" can be measured.

    The values are Isaac Lab's own for its Franka reach task, which trained well on this laptop (EXP-007). Only three are
    different, and they are marked "changed".
"""
from isaaclab.utils import configclass

from isaaclab_rl.rsl_rl import RslRlMLPModelCfg, RslRlOnPolicyRunnerCfg, RslRlPpoAlgorithmCfg


@configclass
class RingReachAgentCfg(RslRlOnPolicyRunnerCfg):
    """Settings for training the ring task with PPO.

    Attributes:
        num_steps_per_env: How many decisions each arm makes per iteration (24 is 1.2 seconds of practice).
        max_iterations: When to stop. --max_iterations changes it.
        save_interval: Save the policy every this many iterations.
        experiment_name: The folder under logs/rsl_rl where results are saved.
        actor: The policy network: two layers of 64 cells.
        critic: The network that predicts the score.
        algorithm: The settings of PPO itself.
    """

    num_steps_per_env = 24
    max_iterations = 1000
    save_interval = 50
    experiment_name = "mycobot_ring_reach"
    actor = RslRlMLPModelCfg(
        hidden_dims=[64, 64],
        activation="elu",
        obs_normalization=True,         # changed: rescale the inputs, because metres here are tiny next to radians
        distribution_cfg=RslRlMLPModelCfg.GaussianDistributionCfg(init_std=1.0),    # how randomly it moves at first
    )
    critic = RslRlMLPModelCfg(
        hidden_dims=[64, 64],
        activation="elu",
        obs_normalization=True,         # changed: as above
    )
    algorithm = RslRlPpoAlgorithmCfg(
        value_loss_coef=1.0,
        use_clipped_value_loss=True,
        clip_param=0.2,                 # how much the policy may change in one go
        entropy_coef=0.005,             # changed (was 0.01): a smaller reward for trying random things
        num_learning_epochs=8,
        num_mini_batches=4,
        learning_rate=1.0e-3,           # the size of each correction; "adaptive" adjusts it during training
        schedule="adaptive",
        gamma=0.99,                     # how much future score counts compared with score right now
        lam=0.95,
        desired_kl=0.01,
        max_grad_norm=1.0,
    )
