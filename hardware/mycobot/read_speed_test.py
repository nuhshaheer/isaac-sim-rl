"""Delay test 1 of 2: how fast can the real arm tell us its joint angles? It never moves the arm.

What this program does
    It asks the arm for its six joint angles 200 times in a row while the arm stands still. It measures how long every
    answer takes, and how much the answers jump around although nothing moves.

Why
    The policy must know where the arm is, 30 times a second. If an answer takes longer than 1/30 second (33 milliseconds),
    the real arm cannot keep up with the way the policy was trained. In the simulation both numbers are still guesses
    (reading noise and delay in sim/ring_task/arm_errors.py).

How to run it (PowerShell, from the project's main folder). COM5 is the USB port; Windows may give it another number.
    C:\\dev\\mycobot-venv\\Scripts\\python.exe -I hardware\\mycobot\\read_speed_test.py COM5

Words used below
    Reading       One answer of the arm: six joint angles.
    Millisecond   A thousandth of a second (ms).
    Median        The middle value: half of the answers were faster, half were slower.
"""
import statistics
import sys
import time

from pymycobot import MyCobot280

COUNT = 200             # how many times to ask
NEEDED_MS = 1000 / 30   # the policy decides 30 times a second


def main() -> None:
    """Ask for the angles many times and print a summary."""
    port = sys.argv[1] if len(sys.argv) > 1 else "COM5"
    mc = MyCobot280(port, 115200)
    time.sleep(0.5)                                 # give the connection a moment to settle
    try:
        times, readings, failed = [], [], 0
        for _ in range(COUNT):
            before = time.perf_counter()
            angles = mc.get_angles()
            took = (time.perf_counter() - before) * 1000
            if isinstance(angles, list) and len(angles) == 6:
                times.append(took)
                readings.append(angles)
            else:                                   # the library gives -1 or nothing when the arm did not answer
                failed += 1
    finally:
        mc._serial_port.close()

    print(f"asked {COUNT} times, {failed} without a proper answer")
    if len(times) < 10:
        sys.exit("too few answers to say anything. Check the cable, the port and the arm's menu (USB UART).")
    times.sort()
    print(f"time per answer: median {statistics.median(times):.1f} ms, 95% within {times[int(0.95 * len(times)) - 1]:.1f} ms, "
          f"slowest {times[-1]:.1f} ms")
    print(f"that is about {1000 / statistics.mean(times):.0f} answers per second; the policy needs 30 "
          f"({sum(t > NEEDED_MS for t in times)} of {len(times)} answers took longer than {NEEDED_MS:.0f} ms)")
    print("the arm stood still; each joint's answers lay between:")
    for joint in range(6):
        column = [angles[joint] for angles in readings]
        low, high = min(column), max(column)
        print(f"  joint {joint + 1}: {low:8.2f} and {high:8.2f} degrees, a spread of {high - low:.2f}")


if __name__ == "__main__":
    main()
