"""The policy's brain, without the simulator: joint angles go in, the next angles to aim for come out.

What this file does
    In training, Isaac Lab worked out what the policy sees (36 numbers) and passed them through its neural network. The real
    arm has no Isaac Lab, so this file does the same sums with nothing but numpy. It is not run by itself: play_policy.py uses
    it for the real arm.

    Everything it needs comes from one file, policy_pack.npz: the network, the track and the arm's measurements.
    sim/pack_policy.py makes that file.

Why it must match exactly
    A policy only knows the numbers it practised with. If one of the 36 were in another unit or another order, it would still
    answer, but with nonsense. sim/check_policy_brain.py plays the game in Isaac Lab and compares every number and every
    movement. Run it after any change here, or in sim/ring_task/arm_errors.py and track_parts.py.

What the policy sees, in this order
    6   the joint angles, compared with the "normal pose" (the average pose in training)
    6   the joint speeds, from the last two readings
    15  five places on the track, seen from the ring: right here, and 15, 30, 45 and 60 mm ahead
    3   the direction to go in, seen from the ring
    6   the six numbers that it chose last time

Words used below
    Aim       The six angles that the motors are told to go to. Each decision moves the aim by a small step.
    Along     A place on the track, given as the distance from its right-hand end.
    Believed  Worked out from the arm's own readings. Nobody tells the arm where its ring really is.

Units
    Metres and radians, as in sim/. x points forward from the arm, y to its left, z up.
"""
from pathlib import Path

import numpy as np


class Brain:
    """The trained policy, together with its track and its memory of the last decision."""

    def __init__(self, pack):
        """Load everything the policy needs.

        Args:
            pack: The file made by sim/pack_policy.py, or its contents.
        """
        self.pack = pack = dict(np.load(pack)) if isinstance(pack, (str, Path)) else pack
        self.name, self.track_name = str(pack["name"]), str(pack["track_name"])
        self.line, self.heading, self.length = pack["line"], pack["heading"], float(pack["length"])
        self.plan = pack["plan"]                            # joint angles that follow the track; only the first are used
        self.decision_s = 1 / float(pack["decisions"])      # the time between two decisions in training
        # Points along both posts, which stand on the table straight below the ends of the track.
        self.posts = np.concatenate([np.linspace([*end[:2], pack["table_z"]], end, 20) for end in self.line[[0, -1]]])
        self.begin(self.plan[0])

    def begin(self, aim: np.ndarray) -> None:
        """Get ready for a new try, going from the right-hand end to the left.

        Args:
            aim: The joint angles that the arm was sent to for its start.
        """
        self.aim = np.array(aim, dtype=float)
        self.way, self.trips = 1.0, 0                       # 1 is from right to left, -1 is back; ends reached so far
        self.before = None                                  # the reading at the last decision
        self.action = np.zeros(6)                           # the six numbers chosen last time
        self.seen = np.zeros(36)

    # ------------------------------------------------------------------------------------------------------------------
    # Where is the ring?
    # ------------------------------------------------------------------------------------------------------------------
    def ring(self, angles) -> tuple[np.ndarray, np.ndarray]:
        """Work out where the middle of the ring is, and which way it is turned.

        It starts at the arm's base and works along the arm. Each joint turns everything that comes after it.

        Args:
            angles: The six joint angles.

        Returns:
            The middle of the ring, and a 3 x 3 grid of numbers that describes its turn (a rotation matrix).
        """
        place, turn = np.zeros(3), np.eye(3)
        for frame, angle in zip(self.pack["joint_frames"], angles):
            c, s = np.cos(angle), np.sin(angle)
            place = place + turn @ frame[:3, 3]
            turn = turn @ frame[:3, :3] @ np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        return place + turn[:, 2] * float(self.pack["stick"]), turn

    def on_track(self, middle: np.ndarray) -> tuple[float, float]:
        """Find the place on the track that is closest to the middle of the ring.

        Args:
            middle: The middle of the ring.

        Returns:
            How far along the track that is, and how far the middle of the ring is from the middle of the track.
        """
        nearest = int(np.linalg.norm(self.line - middle, axis=1).argmin())
        direction, rest = self.heading[nearest], middle - self.line[nearest]
        beyond = float(rest @ direction)                    # the small step from that point to the exact place beside it
        along = nearest * self.length / (len(self.line) - 1) + beyond
        return along, float(np.linalg.norm(rest - beyond * direction))

    def gap(self, angles, hole_mm: float) -> float:
        """Work out how much space a ring would have left at these joint angles. Zero or less would be a touch.

        This believes the arm's own readings and the planned place of the track. The real gap can be a few mm different.

        Args:
            angles: The six joint angles.
            hole_mm: How wide the hole in the ring is, in millimetres.
        """
        middle, turn = self.ring(angles)
        wire = float(self.pack["wire_r"])
        ring_r = hole_mm / 2000 + wire                      # from the ring's middle to the middle of its metal

        def distance(points):
            seen = (points - middle) @ turn                 # as seen from the ring: x points through the hole
            return np.hypot(np.linalg.norm(seen[:, 1:], axis=1) - ring_r, seen[:, 0]).min()

        return min(distance(self.line) - wire - float(self.pack["track_r"]),
                   distance(self.posts) - wire - float(self.pack["post_r"]))

    # ------------------------------------------------------------------------------------------------------------------
    # What next?
    # ------------------------------------------------------------------------------------------------------------------
    def look(self, angles: np.ndarray) -> np.ndarray:
        """Put together the 36 numbers that the policy sees.

        Args:
            angles: The six joint angles as the arm reports them now.
        """
        margin, last = float(self.pack["end_margin"]), len(self.line) - 1
        middle, turn = self.ring(angles)
        along = self.on_track(middle)[0]
        # Near an end, all five places stop at the turning point, so the policy can see it coming.
        ahead = np.clip(along + self.way * self.pack["look_ahead"], margin, self.length - margin) / self.length * last
        row = np.minimum(ahead.astype(int), last - 1)
        part = (ahead - row)[:, None]
        places = self.line[row] * (1 - part) + self.line[row + 1] * part
        speeds = np.zeros(6) if self.before is None else (angles - self.before) / self.decision_s
        return np.concatenate([angles - self.pack["normal_pose"], speeds, ((places - middle) @ turn).ravel(),
                               self.heading[row[0]] * self.way @ turn, self.action])

    def think(self, seen: np.ndarray) -> np.ndarray:
        """Pass what the policy sees through its neural network: three layers of multiplying and adding.

        Args:
            seen: The 36 numbers.

        Returns:
            Six numbers, one per joint. 1 means the largest step forward and -1 the largest step back.
        """
        pack = self.pack
        x = (seen - pack["mean"]) / pack["spread"]          # bring all the numbers to about the same size
        for layer in ("1", "2"):
            x = pack["weights" + layer] @ x + pack["bias" + layer]
            x = np.where(x > 0, x, np.expm1(np.minimum(x, 0)))      # the "elu" bend: without it, layers would add nothing
        return pack["weights3"] @ x + pack["bias3"]

    def arrived(self, angles: np.ndarray) -> bool:
        """Check whether the ring has reached the end that it was heading for, going by the arm's readings.

        Args:
            angles: The six joint angles as the arm reports them now.
        """
        margin = float(self.pack["end_margin"] + self.pack["close_to_end"])
        along = self.on_track(self.ring(angles)[0])[0]
        return along >= self.length - margin if self.way > 0 else along <= margin

    def decide(self, angles: np.ndarray) -> np.ndarray:
        """Make one decision: look, think, and move the aim by a small step.

        Args:
            angles: The six joint angles as the arm reports them now.

        Returns:
            The six angles to aim for next.

        Raises:
            ValueError: If the network's answer is not a set of ordinary numbers.
        """
        if self.before is not None and self.arrived(angles):
            self.trips += 1
            self.way = -self.way                            # the other end is the new target
        self.seen = self.look(angles)
        self.action = self.think(self.seen)
        if not np.isfinite(self.action).all():
            raise ValueError(f"the policy's answer makes no sense: {self.action}")
        low, high = self.pack["limits"].T
        self.aim = np.clip(self.aim + np.clip(self.action, -1, 1) * float(self.pack["step"]), low, high)
        self.before = np.array(angles, dtype=float)
        return self.aim
