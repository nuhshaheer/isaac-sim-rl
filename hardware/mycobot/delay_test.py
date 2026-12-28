"""Delay test 2 of 2: how long after an order do we see the real arm move? THE ARM MOVES: joint 6 only, 10 degrees.

What this program does
    It orders joint 6 (the round end plate) to turn 10 degrees, and at once starts reading its angle as fast as possible. It
    notes when the angle has clearly changed. The joint needs some time to turn that far, so the program also draws a line
    through the readings and follows it back to where the movement began. Then it turns the joint back, and repeats this
    ten times. Every single reading is saved in hardware/mycobot/measurements/, so that odd turns can be looked at later.

Why
    The policy learned to play while seeing where the arm was up to 67 milliseconds ago. That number is a guess, and it
    matters more than all the other errors together (experiment EXP-015). This measures the whole trip on the real arm: the
    order travels to the arm, the motor starts to turn, and the new angle travels back.

How to run it (PowerShell, from the project's main folder). Stand next to the arm, with nothing attached to the end plate.
    C:\\dev\\mycobot-venv\\Scripts\\python.exe -I hardware\\mycobot\\delay_test.py COM5

How it stays safe
    Only joint 6 moves. It spins the end plate in place and moves no weight outward. It turns as slowly and as far as in
    nudge_j6.py, which this arm has done before. The program checks the arm first and waits for you to press Enter. An
    error or Ctrl+C tells the arm to stop.

Words used below
    Order         A command from the computer to the arm.
    Reading       An answer from the arm: six joint angles.
    Millisecond   A thousandth of a second (ms).
"""
import csv
import statistics
import sys
import time
from pathlib import Path

from pymycobot import MyCobot280

JOINT = 6
TURN_DEG = 10.0         # how far to turn
SPEED = 15              # pymycobot speed, 1-100; the same as in nudge_j6.py
REPEATS = 10            # there and back counts as one
SEEN_DEG = 0.5          # the joint counts as moving when its angle has changed by this much
LINE_DEG = (0.5, 5.0)   # the readings used for the line: between these changes the joint turns steadily
WATCH_S = 3.0           # how long to watch each turn
REST_S = 1.0            # pause between turns, so that every turn starts from standing still
FOLDER = Path(__file__).resolve().parent / "measurements"       # where the readings are saved
LIMIT_DEG = 170.0       # joint 6 may turn to 180; stay clear of that
MAX_TEMP_C = 55         # do not start with a hot motor
DECISION_MS = 1000 / 30     # the policy decides 30 times a second

# Safety: stop right here if somebody changes the numbers above to something risky.
assert JOINT == 6 and abs(TURN_DEG) <= 15 and SPEED <= 15, "this program only makes small, slow turns with joint 6"


def read_angles(mc):
    """Ask for the joint angles once.

    Args:
        mc: The connection to the arm.

    Returns:
        The six angles in degrees, or None if the arm gave no proper answer.
    """
    angles = mc.get_angles()
    return angles if isinstance(angles, list) and len(angles) == 6 else None


def check_arm(mc) -> float:
    """Make sure that it is safe to move, or end the program.

    Args:
        mc: The connection to the arm.

    Returns:
        The angle of joint 6 now.
    """
    angles, temps = read_angles(mc), mc.get_servo_temps()
    print(f"angles: {angles}\nmotor temperatures: {temps}")
    if angles is None or not isinstance(temps, list) or len(temps) != 6:
        sys.exit("the arm did not answer properly; not moving")
    if mc.is_all_servo_enable() != 1:
        sys.exit("not all motors are switched on; not moving")
    if max(temps) > MAX_TEMP_C:
        sys.exit(f"a motor is warmer than {MAX_TEMP_C} degrees; let the arm cool down first")
    return angles[JOINT - 1]


def time_one_turn(mc, target: float, name: str, notes: list):
    """Order one turn and watch joint 6 until it moves.

    Args:
        mc: The connection to the arm.
        target: The angle to turn to, in degrees.
        name: What to call this turn in the saved file.
        notes: The list to which every reading is added.

    Returns:
        Three numbers: the milliseconds from the order to the first reading that clearly shows the movement, the same to the
        moment the movement began (from the line), and how fast the joint turned, in degrees per second. The last two are
        "nan" (not a number) if there were too few readings for a line. Or None if no movement was seen.
    """
    start = None
    for _ in range(10):                             # a single failed reading is no problem: ask again
        start = start or read_angles(mc)
    if start is None:
        raise RuntimeError("the arm stopped answering")
    ordered = time.perf_counter()
    # "_async" sends the order once and does not wait. Without it, the library waits for an answer and may repeat the order.
    mc.send_angle(JOINT, target, SPEED, _async=True)
    seen, line = None, []
    while time.perf_counter() - ordered < WATCH_S:
        asked = (time.perf_counter() - ordered) * 1000
        angles = read_angles(mc)
        now = (time.perf_counter() - ordered) * 1000
        notes.append((name, f"{target:.2f}", f"{asked:.1f}", f"{now:.1f}", angles[JOINT - 1] if angles else ""))
        if angles is None:
            continue
        turned = abs(angles[JOINT - 1] - start[JOINT - 1])
        if seen is None and turned >= SEEN_DEG:
            seen = now
        if LINE_DEG[0] <= turned <= LINE_DEG[1]:
            line.append((now, turned))
    if seen is None:
        return None
    if len(line) < 3 or line[-1][1] - line[0][1] < 2.0:     # too few different angles for a trustworthy line
        return seen, float("nan"), float("nan")
    slope, at_zero = statistics.linear_regression([t for t, _ in line], [d for _, d in line])
    return seen, -at_zero / slope, slope * 1000


def main() -> None:
    """Check the arm, make the turns and print the delays."""
    port = sys.argv[1] if len(sys.argv) > 1 else "COM5"
    mc = MyCobot280(port, 115200)
    time.sleep(0.5)                                 # give the connection a moment to settle
    seen_at, began_at, notes, lost = [], [], [], 0
    try:
        home = check_arm(mc)
        away = home + TURN_DEG if home + TURN_DEG <= LIMIT_DEG else home - TURN_DEG
        print(f"\njoint 6 will turn from {home:.1f} to {away:.1f} degrees and back, {REPEATS} times, slowly. Nothing else moves.")
        if input("Stand next to the arm. Press Enter to start, or type q to quit: ").strip():
            sys.exit("nothing was moved")
        for number in range(REPEATS):
            for name, target in (("there", away), ("back", home)):
                now = read_angles(mc)
                if now and abs(now[JOINT - 1] - target) < TURN_DEG / 2:
                    print(f"turn {number + 1} {name:5s}: skipped, the joint is already there because the last order did nothing")
                    continue
                seen = time_one_turn(mc, target, f"{number + 1} {name}", notes)
                if seen is None:
                    lost += 1
                    print(f"turn {number + 1} {name:5s}: NO MOVEMENT, so the order was probably lost")
                else:
                    seen_at.append(seen[0])
                    if seen[1] == seen[1]:          # only "nan" is not equal to itself
                        began_at.append(seen[1])
                    print(f"turn {number + 1} {name:5s}: seen moving after {seen[0]:.0f} ms, began after about {seen[1]:.0f} ms, "
                          f"at {seen[2]:.0f} degrees per second")
                time.sleep(REST_S)
        end = read_angles(mc)
        print(f"joint 6 started at {home:.2f} and ended at {end[JOINT - 1] if end else float('nan'):.2f} degrees")
    except BaseException as problem:                # any error at all, including Ctrl+C
        if not isinstance(problem, SystemExit):     # sys.exit is used above only while nothing is moving
            mc.stop()
            print("told the arm to stop")
        raise
    finally:
        mc._serial_port.close()
        if notes:                                   # save the readings even if something went wrong
            FOLDER.mkdir(exist_ok=True)
            file = FOLDER / time.strftime("delay_test_%Y-%m-%d_%H-%M-%S.csv")
            with file.open("w", newline="", encoding="utf-8") as out:
                csv.writer(out).writerows([("turn", "target_deg", "asked_ms", "answered_ms", "joint6_deg"), *notes])
            print(f"saved {len(notes)} readings in {file}")

    print(f"\norders that did nothing: {lost}")
    for name, values in (("clearly seen moving", seen_at), ("movement began (from the line)", began_at)):
        if values:
            middle = statistics.median(values)
            print(f"{name}: median {middle:.0f} ms after the order, from {min(values):.0f} to {max(values):.0f} ms, "
                  f"{len(values)} turns = {middle / DECISION_MS:.1f} decisions of the policy")
    print("the simulation uses 0 to 2 decisions")


if __name__ == "__main__":
    main()
