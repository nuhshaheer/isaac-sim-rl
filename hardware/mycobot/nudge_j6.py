"""First movement test: turn only the last joint of the real arm a little, then turn it back.

What this program does
    1. Reads the joint angles and motor temperatures.
    2. Turns joint 6 (the round end plate) by 10 degrees, slowly.
    3. Turns it back to where it started, and reads everything again.

Why
    It was written for the arm's very first movement, before the arm was fixed to the table. Joint 6 only spins the end
    plate and moves no weight outward, so it cannot tip the arm over.

How to run it (PowerShell, from the project's main folder). THE ARM MOVES: stand next to it.
    C:\\dev\\mycobot-venv\\Scripts\\python.exe -I hardware\\mycobot\\nudge_j6.py

If anything goes wrong, or Ctrl+C is pressed, the arm is told to stop.
"""
import sys
import time

from pymycobot import MyCobot280

PORT = "COM5"       # the USB port; Windows may give it another number
JOINT = 6
DELTA_DEG = 10.0    # how far to turn, in degrees
SPEED = 15          # pymycobot speed, 1-100
MAX_DELTA_DEG = 15.0    # refuse to turn further than this
SETTLE_S = 4.0      # seconds to wait for a movement to finish

# Safety: stop right here if somebody changes the numbers above to something risky.
assert JOINT == 6, "this script only moves joint 6"
assert abs(DELTA_DEG) <= MAX_DELTA_DEG, "move too large for an unmounted arm"

mc = MyCobot280(PORT, 115200)
time.sleep(0.5)


def read_state(label):
    """Read and print the joint angles and motor temperatures.

    Args:
        label: A word to print in front, such as "before".

    Returns:
        The six joint angles in degrees.
    """
    angles = mc.get_angles()
    temps = mc.get_servo_temps()
    print(f"{label}: angles={angles} temps={temps}")
    return angles


try:
    start = read_state("before")
    # Without a good reading we do not know where the joint is, so do not move.
    if not isinstance(start, list) or len(start) != 6:
        sys.exit(f"could not read joint angles ({start!r}); not moving")
    j6_start = start[JOINT - 1]
    target = j6_start + DELTA_DEG

    print(f"moving J{JOINT}: {j6_start:.2f} -> {target:.2f} deg at speed {SPEED}")
    mc.send_angle(JOINT, target, SPEED)
    time.sleep(SETTLE_S)
    read_state("after move")

    print(f"returning J{JOINT}: -> {j6_start:.2f} deg at speed {SPEED}")
    mc.send_angle(JOINT, j6_start, SPEED)
    time.sleep(SETTLE_S)
    read_state("after return")
except BaseException:       # any error at all, including Ctrl+C
    mc.stop()
    print("stopped the arm after an error")
    raise
finally:
    mc._serial_port.close()
