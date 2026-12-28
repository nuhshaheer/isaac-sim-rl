"""The virtual world of the buzz wire game, with the right ring in the picture.

What this file does
    Isaac Lab builds the world and runs the training loop. This adds one thing: before the world is built, it draws the
    ring in the size that was chosen for this run (ring_hole_mm in track_parts.py).

Why
    The size can be chosen in the training command. Isaac Lab reads the command after it has read our settings, so only
    here is the final size known. The ring in the picture has no effect on the game: the referee in track_parts.py
    judges with numbers.
"""
from buzz_track import ring_mesh

from isaaclab.envs import ManagerBasedRLEnv

from .env_cfg import RING_COLOUR, shape


class BuzzWireEnv(ManagerBasedRLEnv):
    """Isaac Lab's training world, with a ring of the chosen size."""

    def __init__(self, cfg, render_mode: str | None = None, **kwargs):
        """Draw the ring, then build the world.

        Args:
            cfg: The settings of the game, from track_cfg.py.
            render_mode: Passed on to Isaac Lab.
            kwargs: Passed on to Isaac Lab.
        """
        cfg.scene.ring.spawn = shape(ring_mesh(cfg.commands.track.ring_hole_mm / 2000), RING_COLOUR)
        super().__init__(cfg, render_mode, **kwargs)
