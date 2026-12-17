"""First-motion test for an unmounted myCobot 280 M5: rotate only joint 6 (the end flange) by a small angle, slowly,
then return it to where it started. Joint 6 moves no arm mass outward, so it cannot tip the unmounted arm."""
import sys
import time

from pymycobot import MyCobot280

PORT = "COM5"
JOINT = 6
DELTA_DEG = 10.0
SPEED = 15          # pymycobot speed, 1-100
MAX_DELTA_DEG = 15.0
SETTLE_S = 4.0

assert JOINT == 6, "this script only moves joint 6"
assert abs(DELTA_DEG) <= MAX_DELTA_DEG, "move too large for an unmounted arm"

mc = MyCobot280(PORT, 115200)
time.sleep(0.5)


def read_state(label):
    angles = mc.get_angles()
    temps = mc.get_servo_temps()
    print(f"{label}: angles={angles} temps={temps}")
    return angles


try:
    start = read_state("before")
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
except BaseException:
    mc.stop()
    print("stopped the arm after an error")
    raise
finally:
    mc._serial_port.close()
