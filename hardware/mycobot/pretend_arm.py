"""A pretend arm: it answers like the real one, but nothing moves. For rehearsing play_policy.py without any risk.

What this file does
    play_policy.py --pretend uses this instead of the real connection. It understands the same few commands and sends the same
    kind of messages back. Nothing is plugged in, and no 3D picture is shown.

How real is it?
    It behaves like arm B's joint 6 as far as that was measured on 2026-12-28 (docs/environment_setup.md, section 9): an answer
    takes 13 ms, an order starts to work after about 80 ms, a joint stops 0.65 degrees short on the side it comes from, and it
    turns at up to 1.75 degrees a second for every step of the speed setting. All six joints get the same values, although only
    joint 6 was measured. It knows nothing about weight, so the real arm may do worse.

Two things can go wrong on purpose, about 13 seconds after the first order, to show that the program notices:
    silent    the arm stops answering
    stuck     joint 2 stops moving, as if something was in its way
"""
import struct
import time
from collections import deque

import numpy as np
from mount_reach_test import points

ANSWER_S, WORKS_S = 0.013, 0.080    # how long an answer takes, and how long until an order starts to work
SHORT_DEG = 0.65                    # how far a joint stops short of where it was told to go
RATE = 1.75                         # degrees a second for every step of the speed setting (26 at 15, measured)
FAULT_AFTER = 260                   # orders until the chosen fault begins; 20 orders are one second
FAULTS = ("", "silent", "stuck")
ANGLES_KIND, ORDER_KIND = 0x20, 0x22        # the kind numbers of the messages, as in stream_test.py


class PretendPort:
    """Stands in for the USB connection: questions go in, answers come out a little later."""

    def __init__(self, arm):
        """Start with nothing on its way.

        Args:
            arm: The pretend arm that this connection belongs to.
        """
        self.arm, self.coming = arm, deque()

    def write(self, message: bytes) -> None:
        """Receive a question from the computer. The only question that it knows is "where are you?"."""
        if message[3] == ANGLES_KIND and not self.arm.fault_now("silent"):
            numbers = b"".join(struct.pack(">h", round(angle * 100)) for angle in self.arm.now())
            self.send(ANSWER_S, bytes([0xFE, 0xFE, 14, ANGLES_KIND]) + numbers + b"\xfa")

    def send(self, wait: float, message: bytes) -> None:
        """Put a message on its way to the computer.

        Args:
            wait: How many seconds it takes to arrive.
            message: Its contents.
        """
        self.coming.append((time.perf_counter() + wait, message))

    @property
    def in_waiting(self) -> int:
        """How many bytes have arrived by now."""
        return sum(len(message) for when, message in self.coming if when <= time.perf_counter())

    def read(self, count: int) -> bytes:
        """Hand over what has arrived.

        Args:
            count: The most bytes to hand over. Messages are never cut in half.
        """
        got = b""
        while self.coming and self.coming[0][0] <= time.perf_counter() and len(got) < count:
            got += self.coming.popleft()[1]
        return got

    def close(self) -> None:
        """Nothing to unplug."""


class MyCobot280:
    """Stands in for pymycobot's class of the same name, with only the commands that play_policy.py uses."""

    def __init__(self, fault: str = "", place=None):
        """Start standing still.

        Args:
            fault: What should go wrong: "silent", "stuck", or nothing.
            place: Where the joints are at the start, in degrees. Upright if nothing is given.
        """
        self.fault, self._serial_port = fault, PretendPort(self)
        upright = [0.4, -0.3, 0.2, 0.5, -0.4, 10.0]
        self.place = np.array(upright if place is None else place, dtype=float)     # where the joints are
        self.goal, self.speed = self.place.copy(), 15
        self.waiting, self.moved_at, self.count, self.mode = deque(), time.perf_counter(), 0, 0

    def fault_now(self, name: str) -> bool:
        """Check whether a fault has begun."""
        return self.fault == name and self.count > FAULT_AFTER

    def now(self) -> list[float]:
        """Work out where the joints are at this moment, in degrees."""
        clock = time.perf_counter()
        while self.waiting and self.waiting[0][0] <= clock:
            when, goal, speed = self.waiting.popleft()
            self._move(when)
            self.goal, self.speed = goal, speed
        self._move(clock)
        return self.place.tolist()

    def _move(self, until: float) -> None:
        """Turn every joint towards its goal, no faster than the speed setting allows.

        Args:
            until: The moment up to which it moves.
        """
        most = RATE * self.speed * (until - self.moved_at)
        stop = np.clip(self.place, self.goal - SHORT_DEG, self.goal + SHORT_DEG)
        step = np.clip(stop - self.place, -most, most)
        if self.fault_now("stuck"):
            step[1] = 0.0
        self.place, self.moved_at = self.place + step, until

    def send_angles(self, angles: list[float], speed: int, _async: bool = False) -> None:
        """Receive an order for all six joints. A new order replaces the old one, as in refresh mode."""
        self.count += 1
        self.waiting.append((time.perf_counter() + WORKS_S, np.array(angles, dtype=float), speed))
        if not self.fault_now("silent"):
            self._serial_port.send(0.007, bytes([0xFE, 0xFE, 3, ORDER_KIND, 1, 0xFA]))

    def stop(self) -> None:
        """Stay where it is, and forget all orders."""
        self.goal = np.array(self.now())
        self.waiting.clear()

    def get_angles(self) -> list[float]:
        """Say where the joints are, in degrees."""
        return [round(angle, 2) for angle in self.now()]

    def get_coords(self) -> list[float]:
        """Say where the end plate is, in mm. Its turn is not worked out, because nobody asks for it."""
        return [*points(self.now())[5].tolist(), 0.0, 0.0, 0.0]

    def get_servo_temps(self) -> list[int]:
        """All motors are cool."""
        return [25] * 6

    def is_all_servo_enable(self) -> int:
        """All motors are switched on."""
        return 1

    def get_fresh_mode(self) -> int:
        """Say whether refresh mode is on."""
        return self.mode

    def set_fresh_mode(self, mode: int) -> None:
        """Switch refresh mode on (1) or off (0)."""
        self.mode = mode
