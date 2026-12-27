"""Slow full-reach test of the desk mount (D-010) for a myCobot 280 M5. The user runs it, standing at the arm.

  python -I mount_reach_test.py --plan    print and check every move; opens no port
  python -I mount_reach_test.py           run it: one joint at a time, small steps, Enter before every step
  python -I mount_reach_test.py --fold    fold the arm from upright to its rest pose, before powering off

Route: rest pose -> upright -> J1 to 0 -> lean forward to full reach -> swing left and right -> back the same way.
Every pose is checked first with the link geometry of the official URDF (mycobot_ros2, commit 98fe056bdb9c).
Any error, a "q", or Ctrl+C sends stop. The servos then stay on and hold the arm; they are never released here.
"""
import sys
import time

import numpy as np

PORT = "COM5"
SPEED = 15                # pymycobot speed, 1-100
STEP_DEG = 20.0           # largest single move
REACH_J2 = -90.0          # upper arm horizontal, pointing forward
SWING = (45.0, -25.0)     # J1 at full reach; unequal because the wrist sits 65 mm to one side
LIMITS = (168, 140, 150, 150, 155, 180)   # the tighter of the firmware's and the URDF's
MIN_Z = 40.0              # mm above the arm's base for every joint centre; the table is at -32
TABLE_HALF_W = 190.5      # 15 in table, arm on its centre line
MAX_OVERFOLD_DEG = 3.0    # the arm may rest this far past a limit, if the first move only lifts it back inside
MIN_REST_Z = 20.0         # mm; the lowest a joint centre may be in that rest pose
MIN_COLUMN_GAP = 45.0     # mm between the wrist's centre lines and the shoulder column's axis
ARRIVE_DEG = 3.0          # accepted distance from the target
MOVE_TIMEOUT_S = 10.0
MAX_TEMP_C = 55
MAX_MODEL_ERR_MM = 25.0
DOC_REST = [3.77, -141.76, 91.4, -112.06, -4.48, -154.51]   # arm B on the mount, 2026-12-26; used by --plan and --fold

H = np.pi / 2
JOINTS = [((0, 0, 131.56), (0, 0, 0)), ((0, 0, 0), (0, H, -H)), ((-110.4, 0, 0), (0, 0, 0)),
          ((-96, 0, 64.62), (0, 0, -H)), ((0, -73.18, 0), (H, -H, 0)), ((0, 45.6, 0), (-H, 0, 0))]


def transform(xyz, rpy):
    (cr, cp, cy), (sr, sp, sy) = np.cos(rpy), np.sin(rpy)
    m = np.eye(4)
    m[:3, :3] = [[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                 [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                 [-sp, cp * sr, cp * cr]]
    m[:3, 3] = xyz
    return m


def points(angles):
    """Positions (mm) of the six joint centres; the last is the flange."""
    m, out = np.eye(4), []
    for (xyz, rpy), a in zip(JOINTS, np.radians(angles)):
        m = m @ transform(xyz, rpy) @ transform((0, 0, 0), (0, 0, a))
        out.append(m[:3, 3].copy())
    return np.array(out)


def column_gap(p):
    """Smallest distance from the wrist and flange segments to the shoulder column's axis, below its top."""
    s = np.concatenate([p[3] + (p[4] - p[3]) * np.linspace(0, 1, 15)[:, None],
                        p[4] + (p[5] - p[4]) * np.linspace(0, 1, 15)[:, None]])
    dz = np.maximum(s[:, 2] - 131.56, 0)
    return np.sqrt(s[:, 0] ** 2 + s[:, 1] ** 2 + dz ** 2).min()


def add_moves(poses, joint, goal):
    start = poses[-1][joint]
    n = int(np.ceil(abs(goal - start) / STEP_DEG))
    for k in range(1, n + 1):
        q = list(poses[-1])
        q[joint] = round(start + (goal - start) * k / n, 2)
        poses.append(q)


def build(rest):
    """Return (upright, reach): two lists of poses. Each pose differs from the one before in one joint."""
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
    out = [list(pose)]
    add_moves(out, 0, goal)
    return out


def check(poses):
    """List every problem along the way, sampled every degree or so between poses."""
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
    """True if this first move takes a slightly over-folded or low rest pose up and back inside the limits."""
    low = [points(np.array(a) + (np.array(b) - np.array(a)) * t)[2:, 2].min() for t in np.linspace(0, 1, 21)]
    over = np.abs(a) - LIMITS
    return bool(over.max() <= MAX_OVERFOLD_DEG and (np.abs(b) <= LIMITS).all() and low[0] >= MIN_REST_Z
                and low[-1] >= MIN_Z and (np.diff(low) > 0).all())


def check_unfold(up):
    """check(), except that a safe lift out of the rest pose may start past a limit or below MIN_Z."""
    if not lifts_clear(up[0], up[1]):
        return check(up)
    first = [b for b in check(up[:2]) if "joint limit" not in b and "above the arm's base" not in b]
    return first + check(up[1:])


def fold_route(up):
    """The unfold route backwards, ending 1 degree inside the limits even if the arm started past one."""
    lim = np.array(LIMITS) - 1.0
    return up[:0:-1] + [np.clip(up[0], -lim, lim).round(2).tolist()]


def describe(a, b):
    j = next(k for k in range(6) if a[k] != b[k])
    f = points(b)[5]
    return f"J{j + 1} {a[j]:7.1f} -> {b[j]:7.1f}   flange x={f[0]:4.0f} y={f[1]:4.0f}, {f[2] + 32:3.0f} mm above table"


def ask(text):
    return input(text).strip().lower()


def read(fn, valid, tries=5):
    for _ in range(tries):
        v = fn()
        if valid(v):
            return v
        time.sleep(0.2)
    raise RuntimeError(f"no valid reply from {fn.__name__}: {v!r}")


def six(v):
    return isinstance(v, list) and len(v) == 6


class Runner:
    def __init__(self, mc):
        self.mc = mc

    def angles(self):
        return read(self.mc.get_angles, six)

    def follow(self, poses):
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
