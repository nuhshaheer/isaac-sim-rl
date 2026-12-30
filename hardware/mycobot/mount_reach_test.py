"""Desk mount test: does the 3D-printed base hold the real arm when it stretches out as far as it can?

What this program does
    It moves the real arm slowly through a fixed route, one joint and at most 20 degrees at a time:
        folded -> upright -> joint 1 to 0 -> lean forward to full reach -> swing left and right -> back the same way
    You press Enter before every step. At several points it asks whether the base, pins or clamps moved.

Why
    A stretched-out arm pulls hardest on the base. If the base lets go, it should happen slowly with you watching, and
    not in the middle of a game (decision D-010).

How to run it (PowerShell, from the project's main folder). WITHOUT --plan THE ARM MOVES: stand next to it.
    C:\\dev\\mycobot-venv\\Scripts\\python.exe -I hardware\\mycobot\\mount_reach_test.py --plan
        only prints and checks every move; it does not connect to the arm
    ... mount_reach_test.py           runs the test
    ... mount_reach_test.py --fold    folds the arm from upright to its resting pose, before switching it off

How it stays safe
    Every pose is checked beforehand with the arm's measurements from the official robot file (mycobot_ros2, commit
    98fe056bdb9c): joint limits, height above the table, table edges, and the arm not hitting itself.
    An error, a "q" or Ctrl+C stops the arm. The motors then stay on and hold it. They are never switched off here,
    because the arm would drop.

Words used below
    J1 ... J6   The six joints, counted from the base.
    Pose        The six joint angles at one moment. A route is a list of poses.
    Flange      The round plate at the end of the arm.
    Column      The upright part of the arm above the base.

Units
    Millimetres and degrees, as the arm's own software uses. (The programs in sim/ use metres and radians.)
"""
import sys
import time

import numpy as np

PORT = "COM5"
SPEED = 15                # pymycobot speed, 1-100
STEP_DEG = 20.0           # largest single move
REACH_J2 = -90.0          # upper arm horizontal, pointing forward
SWING = (45.0, -45.0)     # J1 at full reach, to the left and to the right: as far as the tracks go
LIMITS = (168, 140, 150, 150, 155, 180)   # the tighter of the firmware's and the URDF's
MIN_Z = 40.0              # mm above the arm's base for every joint centre; the table is at -32
TABLE_HALF_W = 381.0      # half of the 762 mm (30 in) table; the arm is in the middle of its long side
MAX_OVERFOLD_DEG = 3.0    # the arm may rest this far past a limit, if the first move only lifts it back inside
MIN_REST_Z = 20.0         # mm; the lowest a joint centre may be in that rest pose
MIN_COLUMN_GAP = 45.0     # mm between the wrist's centre lines and the shoulder column's axis
ARRIVE_DEG = 3.0          # accepted distance from the target
MOVE_TIMEOUT_S = 10.0
MAX_TEMP_C = 55
MAX_MODEL_ERR_MM = 25.0
DOC_REST = [3.77, -141.76, 91.4, -112.06, -4.48, -154.51]   # arm B on the mount, 2026-12-26; used by --plan and --fold

H = np.pi / 2             # a quarter turn
# Where each joint sits, seen from the one before it: (position in mm, turn in radians), from the official robot file.
JOINTS = [((0, 0, 131.56), (0, 0, 0)), ((0, 0, 0), (0, H, -H)), ((-110.4, 0, 0), (0, 0, 0)),
          ((-96, 0, 64.62), (0, 0, -H)), ((0, -73.18, 0), (H, -H, 0)), ((0, 45.6, 0), (-H, 0, 0))]


def transform(xyz, rpy):
    """Combine a shift and a turn into one 4 x 4 grid of numbers (a matrix), so that they can be chained.

    Args:
        xyz: The shift in mm.
        rpy: The turn around the x, y and z axes, in radians.
    """
    (cr, cp, cy), (sr, sp, sy) = np.cos(rpy), np.sin(rpy)
    m = np.eye(4)
    m[:3, :3] = [[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                 [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                 [-sp, cp * sr, cp * cr]]
    m[:3, 3] = xyz
    return m


def points(angles):
    """Work out where the six joints are for given joint angles.

    Args:
        angles: The six joint angles in degrees.

    Returns:
        The position of each joint's centre in mm. The last one is the flange.
    """
    m, out = np.eye(4), []
    for (xyz, rpy), a in zip(JOINTS, np.radians(angles)):
        m = m @ transform(xyz, rpy) @ transform((0, 0, 0), (0, 0, a))
        out.append(m[:3, 3].copy())
    return np.array(out)


def column_gap(p):
    """Measure how close the wrist comes to the arm's own column.

    Args:
        p: The joint positions from points().

    Returns:
        The smallest distance in mm from the wrist and flange to the line through the middle of the column.
    """
    s = np.concatenate([p[3] + (p[4] - p[3]) * np.linspace(0, 1, 15)[:, None],
                        p[4] + (p[5] - p[4]) * np.linspace(0, 1, 15)[:, None]])
    dz = np.maximum(s[:, 2] - 131.56, 0)
    return np.sqrt(s[:, 0] ** 2 + s[:, 1] ** 2 + dz ** 2).min()


def add_moves(poses, joint, goal):
    """Add small steps to a route that turn one joint to a new angle.

    Args:
        poses: The route so far. The new steps are added to it.
        joint: Which joint to turn, counted from 0.
        goal: The angle to end at, in degrees.
    """
    start = poses[-1][joint]
    n = int(np.ceil(abs(goal - start) / STEP_DEG))
    for k in range(1, n + 1):
        q = list(poses[-1])
        q[joint] = round(start + (goal - start) * k / n, 2)
        poses.append(q)


def build(rest):
    """Make the route from the resting pose to full reach. Each step turns one joint only.

    Args:
        rest: The pose the arm starts in.

    Returns:
        Two routes: from resting to upright, and from upright to full reach.
    """
    up = [list(rest)]
    n = int(np.ceil(max(abs(rest[1]), abs(rest[2])) / STEP_DEG))
    for k in range(1, n + 1):             # alternate, so the forearm stays about as upright as it started
        for j in (1, 2):
            add_moves(up, j, round(rest[j] * (1 - k / n), 2))
    for j in (3, 4, 0):
        add_moves(up, j, 0.0)
    reach = [list(up[-1])]
    add_moves(reach, 1, REACH_J2)
    return up, reach


def swing(pose, goal):
    """Make a route that only turns joint 1, so the stretched arm swings sideways.

    Args:
        pose: Where to start.
        goal: The angle for joint 1 to end at, in degrees.
    """
    out = [list(pose)]
    add_moves(out, 0, goal)
    return out


def check(poses):
    """Look for danger along a route, about every degree and not only at the steps themselves.

    Args:
        poses: The route.

    Returns:
        A list of problems in words. An empty list means that the route is safe.
    """
    bad = []
    for i, (a, b) in enumerate(zip(poses, poses[1:])):
        for t in np.linspace(0, 1, 21):
            q = np.array(a) + (np.array(b) - np.array(a)) * t
            p = points(q)
            if (np.abs(q) > LIMITS).any():
                bad.append(f"step {i + 1}: joint limit")
            if p[2:, 2].min() < MIN_Z:
                bad.append(f"step {i + 1}: only {p[2:, 2].min():.0f} mm above the arm's base")
            if np.abs(p[:, 1]).max() > TABLE_HALF_W:
                bad.append(f"step {i + 1}: past the table's long edge")
            if column_gap(p) < MIN_COLUMN_GAP:
                bad.append(f"step {i + 1}: wrist {column_gap(p):.0f} mm from the column")
    return list(dict.fromkeys(bad))


def lifts_clear(a, b):
    """Check that the first move out of the resting pose is safe.

    The folded arm may rest slightly past a limit or very low. That is fine as long as the first move only lifts it.

    Args:
        a: The resting pose.
        b: The pose after the first move.

    Returns:
        True if the move only goes up, and ends inside all the limits.
    """
    low = [points(np.array(a) + (np.array(b) - np.array(a)) * t)[2:, 2].min() for t in np.linspace(0, 1, 21)]
    over = np.abs(a) - LIMITS
    return bool(over.max() <= MAX_OVERFOLD_DEG and (np.abs(b) <= LIMITS).all() and low[0] >= MIN_REST_Z
                and low[-1] >= MIN_Z and (np.diff(low) > 0).all())


def check_unfold(up):
    """Check the unfolding route like check() does, but allow a safe lift out of the resting pose.

    Args:
        up: The route from resting to upright.

    Returns:
        A list of problems, empty if there are none.
    """
    if not lifts_clear(up[0], up[1]):
        return check(up)
    first = [b for b in check(up[:2]) if "joint limit" not in b and "above the arm's base" not in b]
    return first + check(up[1:])


def fold_route(up):
    """Turn the unfolding route around, to fold the arm again.

    It ends 1 degree inside the limits, even if the arm started slightly past one.

    Args:
        up: The route from resting to upright.
    """
    lim = np.array(LIMITS) - 1.0
    return up[:0:-1] + [np.clip(up[0], -lim, lim).round(2).tolist()]


def describe(a, b):
    """Describe one step in words: which joint turns, and where the flange ends up.

    Args:
        a: The pose before the step.
        b: The pose after it.
    """
    j = next(k for k in range(6) if a[k] != b[k])
    f = points(b)[5]
    return f"J{j + 1} {a[j]:7.1f} -> {b[j]:7.1f}   flange x={f[0]:4.0f} y={f[1]:4.0f}, {f[2] + 32:3.0f} mm above table"


def ask(text):
    """Ask the person at the arm a question, and return the answer in small letters."""
    return input(text).strip().lower()


def read(fn, valid, tries=5):
    """Ask the arm for something, and try again if the answer makes no sense.

    Args:
        fn: The question to ask.
        valid: A test that says whether an answer is usable.
        tries: How often to try.

    Raises:
        RuntimeError: If no usable answer came. The arm is then stopped.
    """
    for _ in range(tries):
        v = fn()
        if valid(v):
            return v
        time.sleep(0.2)
    raise RuntimeError(f"no valid reply from {fn.__name__}: {v!r}")


def six(v):
    """Check that an answer is a list of six values, one per joint."""
    return isinstance(v, list) and len(v) == 6


class Runner:
    """Moves the real arm along a route, step by step, and watches it."""
    def __init__(self, mc):
        """Remember the connection to the arm (mc)."""
        self.mc = mc

    def angles(self):
        """Read the six joint angles, in degrees."""
        return read(self.mc.get_angles, six)

    def follow(self, poses):
        """Move along a route. Wait for Enter before every step, and check after it.

        Args:
            poses: The route.

        Raises:
            RuntimeError: If you typed q, the arm did not arrive in time, or a motor is too hot.
        """
        for a, b in zip(poses, poses[1:]):
            if ask(f"  {describe(a, b)}   [Enter = move, q = stop] ") != "":
                raise RuntimeError("stopped by the user")
            j = next(k for k in range(6) if a[k] != b[k])
            self.mc.send_angle(j + 1, b[j], SPEED)
            end = time.monotonic() + MOVE_TIMEOUT_S
            while True:
                time.sleep(0.3)
                now = self.angles()
                off = np.abs(np.array(now) - b)
                if off.max() <= ARRIVE_DEG:
                    break
                if time.monotonic() > end:
                    raise RuntimeError(f"did not arrive: target {b}, reads {now}, "
                                       f"error information {self.mc.get_error_information()}")
            temps = read(self.mc.get_servo_temps, six)
            if max(temps) > MAX_TEMP_C:
                raise RuntimeError(f"servo too hot: {temps}")

    def report(self, label):
        """Print the arm's condition, and ask whether the base, pins or clamps moved.

        Args:
            label: Which part of the test this is.
        """
        time.sleep(1.0)
        print(f"\n== {label}\n   angles {self.angles()}")
        print(f"   temps {self.mc.get_servo_temps()}  voltages {self.mc.get_servo_voltages()}  "
              f"error information {self.mc.get_error_information()}")
        note = input("   Did the BASE, PINS or CLAMPS lift, slide or bend? Type 'none' if not, or say what did: ")
        print(f"   NOTE [{label}]: {note}\n")
        if note.strip().lower() not in ("none", "no", "nothing"):
            if ask("   Continue anyway? [yes / anything else = stop] ") != "yes":
                raise RuntimeError("stopped by the user after an observation")


def run(mc):
    """Do the whole test: check the start, then unfold, lean, swing and fold.

    Nothing moves if the arm and the calculations disagree about where the flange is, or if any step looks unsafe.

    Args:
        mc: The connection to the arm.
    """
    r = Runner(mc)
    rest = r.angles()
    print(f"start angles: {rest}\nerror information: {mc.get_error_information()}")
    coords = read(mc.get_coords, six)
    model = points(rest)[5]
    err = float(np.linalg.norm(model - coords[:3]))
    print(f"flange, firmware: {coords[:3]}  URDF: {model.round(1).tolist()}  difference {err:.1f} mm")
    if err > MAX_MODEL_ERR_MM:
        sys.exit("The model and the arm disagree, so the clearance checks cannot be trusted. Nothing was moved.")
    up, reach = build(rest)
    left, right = swing(reach[-1], SWING[0]), swing(reach[-1], SWING[1])
    problems = check_unfold(up) + check(reach) + check(left) + check(right)
    if problems:
        sys.exit("Unsafe route from this start pose. Nothing was moved.\n  " + "\n  ".join(problems))
    if ask("Table clear, bedding back, one hand near the wall plug? [yes] ") != "yes":
        sys.exit("Nothing was moved.")

    print("\nPart 1: unfold to upright")
    r.follow(up)
    r.report("upright")
    print("Part 2: lean forward")
    r.follow(reach[:2])
    if ask("  Is it leaning along the table, AWAY from the clamps? [yes] ") != "yes":
        r.follow(reach[:2][::-1])
        r.follow(fold_route(up))
        print("Folded again. Tell the agent which way it leaned.")
        return
    r.follow(reach[1:])
    r.report("full reach, forward")
    for name, path in (("one side", left), ("other side", right)):
        print(f"Part 3: swing to {name}")
        r.follow(path)
        r.report(f"full reach, J1 {path[-1][0]:+.0f}")
        r.follow(path[::-1])
    print("Part 4: back to the start pose")
    r.follow(reach[::-1])
    r.follow(fold_route(up))
    r.report("back at the start pose")
    print("DONE: full route completed")


def fold(mc):
    """Fold the arm from upright to its resting pose, so that it can be switched off safely.

    Args:
        mc: The connection to the arm.
    """
    r = Runner(mc)
    now = r.angles()
    print(f"start angles: {now}")
    if max(abs(a) for a in now[:5]) > ARRIVE_DEG:
        sys.exit("The arm is not upright, so this route does not apply. Nothing was moved.")
    path = fold_route(build(DOC_REST[:5] + [now[5]])[0])
    problems = check(path[:-1]) + [b for b in check(path[-2:]) if "above the arm's base" not in b]
    lowest = points(path[-1])[2:, 2].min()
    if problems or lowest < MIN_REST_Z:
        sys.exit(f"Unsafe route (lowest {lowest:.0f} mm). Nothing was moved.\n  " + "\n  ".join(problems))
    if ask("Table clear, including under the arm? [yes] ") != "yes":
        sys.exit("Nothing was moved.")
    r.follow(path)
    print(f"DONE: folded. angles {r.angles()}")


def plan():
    """Print and check every step without connecting to the arm."""
    up, reach = build(DOC_REST)
    ok = True
    for name, path in (("unfold to upright", up), ("lean forward", reach), ("swing one side", swing(reach[-1], SWING[0])),
                       ("swing other side", swing(reach[-1], SWING[1]))):
        print(f"\n{name}: {len(path) - 1} steps")
        for a, b in zip(path, path[1:]):
            print("  " + describe(a, b))
        problems = check_unfold(path) if path is up else check(path)
        ok = ok and not problems
        print("  " + ("OK" if not problems else "PROBLEMS:\n    " + "\n    ".join(problems)))
    print("\nPLAN OK" if ok else "\nPLAN NOT SAFE")


def main():
    """Read what was typed after the command and start the right part. On any error, stop the arm."""
    if sys.argv[1:] == ["--plan"]:
        return plan()
    if sys.argv[1:] not in ([], ["--fold"]):
        sys.exit(__doc__)
    action = fold if sys.argv[1:] else run
    from pymycobot import MyCobot280
    mc = MyCobot280(PORT, 115200)
    time.sleep(0.5)
    try:
        action(mc)
    except BaseException as exc:
        if not isinstance(exc, SystemExit):
            mc.stop()
            print("\nSTOPPED. The servos are still on and holding. Hold the arm before you unplug it, or it will drop.")
        raise
    finally:
        mc._serial_port.close()


if __name__ == "__main__":
    main()
