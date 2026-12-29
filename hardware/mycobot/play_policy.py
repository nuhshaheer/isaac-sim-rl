"""Let the trained policy move the real arm, in the air: no ring, no track. WITHOUT --pretend THE ARM MOVES: stand next to it.

What this program does
    1. Checks the arm, and moves it slowly from upright to where the track would begin, on the arm's right.
    2. Lets the policy play: 20 times a second it asks the arm where it is, and the policy chooses the next small step. The end
       plate should glide along an invisible track to the left, turn around, and come back.
    3. Goes back to upright, prints how well it went, and saves every reading and order in hardware/mycobot/measurements/.

Why without a ring and a track first
    Nothing can bend, break or get stuck while we find out whether the policy handles the real arm. The arm knows where its ring
    would be, so the program can already tell how much space a ring would have had.

How to run it (PowerShell, from the project's main folder). First make the file with the policy: sim/pack_policy.py.
    C:\\dev\\mycobot-venv\\Scripts\\python.exe -I hardware\\mycobot\\play_policy.py --pretend
        a rehearsal with a pretend arm. Nothing is connected and nothing moves. Always do this first.
    ... play_policy.py --pretend silent     the pretend arm stops answering halfway: see how the program stops
    ... play_policy.py --pretend stuck      the same, but a joint gets stuck
    ... play_policy.py                      THE REAL ARM, at a quarter of the speed
    ... play_policy.py half                 at half speed; "full" is the speed that it learned with
    ... play_policy.py --home               after a stop: only go back to upright, slowly
    Then fold the arm with  mount_reach_test.py --fold  before you switch it off.

How slow motion works
    At a quarter of the speed the policy decides only 5 times a second, and the program cuts every step into four smaller ones.
    So the arm still gets 20 small orders a second and moves smoothly, and the policy sees the same numbers as at full speed.
    For the policy, time simply passes more slowly.

How it stays safe
    Every order is a tiny step, at most 3 degrees. So when the orders end, for whatever reason, the arm stops almost at once and
    stays there. The motors are never switched off, because the arm would drop. The program stops by itself when
        - no answer has come for 0.3 seconds,
        - a joint is more than 5 degrees away from everything it was told to do in the last 0.7 seconds (something may be in
          its way),
        - the ring would be more than 20 mm away from the middle of the track (the policy has lost its way),
        - the next step would come too close to the table, to the arm itself or to a joint's limit,
        - it takes much longer than it should, anything goes wrong in the program, or you press Ctrl+C.

Words used below
    Decision      The policy looks once and chooses one step for each joint.
    Round         One question, one answer, one order. There are always 20 a second.
    Trip          From one end of the track to the other. Two trips are there and back.
    Refresh mode  A setting of the arm. On: a new order replaces the old one. Off: orders wait in a line. It must be on.

Units
    Degrees and millimetres towards the arm. The policy's brain (policy_brain.py) works in radians and metres.
"""
import argparse
import csv
import sys
import time
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))               # "python -I" does not look in this folder by itself
from mount_reach_test import (MAX_MODEL_ERR_MM, Runner, add_moves, build, check, check_unfold, points,  # noqa: E402
                              read, six)
from policy_brain import Brain  # noqa: E402
from stream_test import FOLDER, Line, check_arm, fastest_seen  # noqa: E402

PACK = HERE / "policy_pack.npz"             # made by sim/pack_policy.py
ROUND_S = 1 / 20                            # 20 orders a second; this arm loses messages at 24 and more
SPLIT = {"quarter": 4, "half": 2, "full": 1}        # into how many smaller steps each decision is cut
SPEED = {"quarter": 15, "half": 35, "full": 35}     # the speed setting: 15 gave 26 degrees a second, 35 at least 47
GLIDE_DEG_S = 15.0                          # the highest speed on the way to and from the track
SILENCE_S = 0.3                             # stop when no answer has come for this long
FOLLOW_DEG, CATCH_UP_S = 5.0, 0.7           # how far a joint may be from everything it was told in the last 0.7 seconds
LOST_MM = 20.0                              # how far the middle of the ring may be from the middle of the track
UPRIGHT_DEG = 3.0                           # joints 1 to 5 this close to 0 count as upright
NEAR_TRACK_DEG = 25.0                       # a pose this close to the track's poses may go straight to upright
WRIST_BACK_DEG = 90.0                       # joint 4 bent further than this can press the end plate against the upper arm
SHOW_HOLES_MM = (40, 30)                    # the rings to report about

assert max(SPEED.values()) <= 35 and GLIDE_DEG_S <= 20, "these speeds have not been tested on the arm"


class Halt(Exception):
    """Raised when the arm must stop. It says why, in words."""


class Arm:
    """Sends small orders to the arm 20 times a second, and stops the program when the arm does not do what it was told."""

    def __init__(self, mc):
        """Prepare the notes.

        Args:
            mc: The connection to the arm, real or pretend.
        """
        self.mc, self.line = mc, Line(mc._serial_port)
        self.line.start_wave("play", ROUND_S)
        self.rows = []                          # what happened in every round, for the file
        self.asked = self.missed = 0

    def wake(self, angles) -> None:
        """Start the clock again after a pause, with the arm standing still.

        Args:
            angles: Where the arm is, or where it was told to be.
        """
        self.next = self.heard = self.line.now()
        self.angles = np.array(angles, dtype=float)
        self.orders = deque([(self.next, self.angles)])

    def listen(self) -> np.ndarray:
        """Wait for the next round, ask the arm where it is, and check that it does what it was told.

        Returns:
            The six joint angles in degrees. If an answer is missing, these are the ones from the round before.

        Raises:
            Halt: If the arm is silent, or does not follow its orders.
        """
        late = None
        while self.line.now() < self.next:
            late = self.line.latest_angles() or late
            time.sleep(0.0005)
        self.next = max(self.next + ROUND_S, self.line.now())       # after a hiccup, do not hurry to catch up
        answer = self.line.ask() or late
        self.asked += 1
        if answer:
            self.angles, self.heard = np.array(answer), self.line.now()
        else:
            self.missed += 1
            if self.line.now() - self.heard > SILENCE_S:
                raise Halt(f"the arm has not answered for {SILENCE_S} seconds")
        while len(self.orders) > 1 and self.orders[1][0] < self.line.now() - CATCH_UP_S:
            self.orders.popleft()
        told = np.array([angles for _, angles in self.orders])
        off = np.maximum(told.min(axis=0) - self.angles, self.angles - told.max(axis=0))
        if off.max() > FOLLOW_DEG:
            raise Halt(f"joint {off.argmax() + 1} is {off.max():.1f} degrees away from where it was told to be. "
                       "Is something in its way?")
        return self.angles

    def order(self, angles, speed: int, phase: str) -> None:
        """Send the arm one small step further.

        Args:
            angles: The six joint angles to go to, in degrees.
            speed: The speed setting.
            phase: What the arm is doing, for the file.
        """
        angles = np.round(np.asarray(angles, dtype=float), 2)
        self.mc.send_angles(angles.tolist(), speed, _async=True)        # sent once, without waiting for a receipt
        self.orders.append((self.line.now(), angles))
        self.rows.append((phase, self.line.now() * 1000, *self.angles, *angles))

    def glide(self, goal, what: str) -> None:
        """Move slowly and smoothly to another pose. All joints start and arrive together.

        Args:
            goal: The six joint angles to go to, in degrees.
            what: Where it is going, in words.

        Raises:
            Halt: If the way there is not safe. Nothing has moved then.
        """
        start, goal = self.orders[-1][1], np.asarray(goal, dtype=float)
        way = [(start + (goal - start) * part).tolist() for part in np.linspace(0, 1, 6)]
        problems = check(way)
        if problems:
            raise Halt(f"the way {what} is not safe: {'; '.join(problems)}")
        # A cosine makes the speed rise and fall gently. Halfway it is pi/2 times the average.
        rounds = int(np.ceil(max(1.0, np.pi / 2 * np.abs(goal - start).max() / GLIDE_DEG_S) / ROUND_S))
        print(f"moving {what}, for about {rounds * ROUND_S:.0f} seconds ...")
        self.wake(start)
        for number in range(1, rounds + 1):
            self.listen()
            self.order(start + (goal - start) * (1 - np.cos(np.pi * number / rounds)) / 2, SPEED["quarter"], "glide")
        for _ in range(10):                     # half a second to arrive, still watching
            self.listen()


def play(arm: Arm, brain: Brain, pace: str, trips: int) -> list[np.ndarray]:
    """Let the policy move the arm along the invisible track.

    Args:
        arm: The arm, waiting where the track begins.
        brain: The policy.
        pace: "quarter", "half" or "full".
        trips: How often to go from one end to the other.

    Returns:
        The angles that the policy aimed for, one row per decision, in degrees.

    Raises:
        Halt: If something is wrong. See the top of this file.
    """
    split, speed = SPLIT[pace], SPEED[pace]
    old = arm.orders[-1][1]
    arm.wake(old)
    brain.begin(np.radians(old))
    aims = [old]
    # At 40 mm a second one trip takes length / 40 seconds. Allow twice that before giving up.
    for _ in range(int(2 * trips * brain.length / 0.040 * 20)):
        angles = arm.listen()
        off = brain.on_track(brain.ring(np.radians(angles))[0])[1] * 1000
        if off > LOST_MM:
            raise Halt(f"the ring would be {off:.0f} mm away from the middle of the track")
        before = brain.trips
        new = np.degrees(brain.decide(np.radians(angles)))
        if brain.trips > before:
            print(f"  reached the {'left' if brain.trips % 2 else 'right'} end")
            if brain.trips == trips:
                return aims
        problems = check([old.tolist(), new.tolist()])
        if problems:
            raise Halt(f"the policy's next step is not safe: {'; '.join(problems)}")
        for part in range(1, split + 1):
            if part > 1:
                arm.listen()
            arm.order(old + (new - old) * part / split, speed, "play")
        old = new
        aims.append(new)
    raise Halt("it takes much longer than it should")


def report(arm: Arm, brain: Brain, aims: list[np.ndarray]) -> None:
    """Print how well the policy played.

    Args:
        arm: The arm, with its notes.
        brain: The policy.
        aims: What play() returned, or nothing if it was stopped.
    """
    rows = [row for row in arm.rows if row[0] == "play"]
    if len(rows) < 20:
        return
    when = np.array([row[1] for row in rows])
    angles = np.array([row[2:8] for row in rows])
    seconds = (when[-1] - when[0]) / 1000
    places = [brain.on_track(brain.ring(np.radians(pose))[0]) for pose in angles]
    along, off = np.array(places).T * 1000
    speed = np.abs(np.diff(along)).sum() / seconds
    print(f"\n{brain.trips} ends reached in {seconds:.0f} seconds, at {speed:.0f} mm a second on average")
    print(f"the ring's middle was {np.median(off):.1f} mm from the track's middle (typical), {off.max():.1f} mm at worst")
    for hole in SHOW_HOLES_MM:
        least = min(brain.gap(np.radians(pose), hole) for pose in angles) * 1000
        print(f"  a ring with a {hole} mm hole would have "
              f"{f'had at least {least:.1f} mm of space left' if least > 0 else 'TOUCHED'}")
    print("  (by the arm's own readings, and with the track exactly in its place; the real space can be a few mm less)")
    fastest = [fastest_seen(np.c_[when, angles[:, joint]]) for joint in range(6)]
    print(f"fastest joint: joint {int(np.argmax(fastest)) + 1}, at {max(fastest):.0f} degrees a second")
    if len(aims) > 2:
        steps = np.diff(aims, axis=0)
        back = (steps[1:] * steps[:-1] < 0) & (np.abs(steps[1:]) > 0.05) & (np.abs(steps[:-1]) > 0.05)
        print(f"shaky: {back.mean():.1%} of the steps went back the other way (a few percent is normal)")
    print(f"{arm.missed} of {arm.asked} questions got no answer in time")


def save(arm: Arm) -> None:
    """Save every reading and order of this run.

    Args:
        arm: The arm, with its notes.
    """
    FOLDER.mkdir(exist_ok=True)
    file = FOLDER / time.strftime("play_policy_%Y-%m-%d_%H-%M-%S.csv")
    with file.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["phase", "time_ms", *(f"{what}{joint}" for what in ("is", "told") for joint in range(1, 7))])
        writer.writerows([(row[0], f"{row[1]:.1f}", *(f"{angle:.2f}" for angle in row[2:])) for row in arm.rows])
    print(f"saved {len(arm.rows)} rounds in {file}")


def refresh_on(mc) -> int:
    """Switch refresh mode on, or end the program.

    Args:
        mc: The connection to the arm.

    Returns:
        What it was before: 1 for on, 0 for off.
    """
    before = read(mc.get_fresh_mode, lambda mode: mode in (0, 1))
    if before == 0:
        mc.set_fresh_mode(1)
        if mc.get_fresh_mode() != 1:
            sys.exit("refresh mode could not be switched on; the policy did not move the arm")
    return before


def way_to_upright(angles: list[float]) -> list[list[float]]:
    """Plan the way from a folded pose to upright, one joint at a time.

    Normally this is the way of the mount test, which unfolds joints 2 and 3 first. But if the upper arm already stands up and
    the wrist is folded back, the end plate rests against the upper arm. Then the arm refuses to turn joint 2 (error information
    19, collision protection; seen on 2026-12-28). So in that case joint 4 opens first and takes the end plate away.

    Args:
        angles: Where the arm is now, in degrees.

    Returns:
        A list of poses. Only one joint changes from each pose to the next.
    """
    if abs(angles[3]) <= WRIST_BACK_DEG or abs(angles[1]) >= 90:
        return build(angles)[0]
    way = [list(angles)]
    add_moves(way, 3, 0.0)
    return way + build(way[-1])[0][1:]


def get_upright(mc, arm: Arm, brain: Brain, angles: list[float]) -> None:
    """Bring the arm to upright from wherever it is, if there is a safe way.

    Args:
        mc: The connection to the arm.
        arm: The same arm, with the notes.
        brain: The policy, which knows the track.
        angles: Where the arm is now, in degrees.

    Raises:
        Halt: If there is no safe way, or the arm does not do a step.
    """
    upright = [0.0] * 5 + [angles[5]]
    if np.abs(angles[:5]).max() <= UPRIGHT_DEG:
        return
    if np.abs(np.degrees(brain.plan) - angles).max(axis=1).min() <= NEAR_TRACK_DEG:
        arm.wake(angles)
        arm.glide(upright, "to upright")
        return
    way = way_to_upright(angles)                # one joint at a time, Enter for every step
    problems = check_unfold(way)
    if problems:
        raise Halt("there is no safe way to upright from here\n  " + "\n  ".join(problems))
    print("the arm is folded. It unfolds one joint at a time, as in the mount test.")
    try:
        Runner(mc).follow(way)
    except RuntimeError as problem:
        raise Halt(f"{problem}\n  (error information 16 to 19 means that the arm's own collision protection is on)") from problem


def main() -> None:
    """Check everything, move to the track, play, and go back. On any problem, stop the arm."""
    parser = argparse.ArgumentParser(description="Let the policy move the arm in the air, without a ring or a track.")
    parser.add_argument("pace", nargs="?", default="quarter", choices=SPLIT, help="how fast; quarter is the slowest")
    parser.add_argument("--pretend", nargs="?", const="", choices=("", "silent", "stuck"), help="rehearse; nothing moves")
    parser.add_argument("--home", action="store_true", help="only go back to upright")
    parser.add_argument("--trips", type=int, default=2, choices=range(1, 11), help="2 is there and back")
    parser.add_argument("--port", default="COM5")
    args = parser.parse_args()
    if not PACK.exists():
        sys.exit(f"{PACK} is missing. Run sim/pack_policy.py first.")
    brain = Brain(PACK)
    print(f"policy {brain.name}\ntrack  {brain.track_name}, {brain.length * 1000:.0f} mm long")

    pretend = args.pretend is not None
    if pretend:
        from pretend_arm import MyCobot280
        mc = MyCobot280(args.pretend)
        print("PRETEND ARM: nothing is connected and nothing moves")
    else:
        from pymycobot import MyCobot280
        mc = MyCobot280(args.port, 115200)
        time.sleep(0.5)                         # give the connection a moment to settle
    arm, aims, old_mode, moving = Arm(mc), [], None, False
    try:
        angles = check_arm(mc)
        coords = read(mc.get_coords, six)
        wrong = float(np.linalg.norm(points(angles)[5] - coords[:3]))
        if wrong > MAX_MODEL_ERR_MM:
            sys.exit(f"the arm and our sums disagree by {wrong:.0f} mm about where the end plate is; nothing was moved")
        if not args.home:
            seconds = args.trips * brain.length / 0.040 * SPLIT[args.pace]
            print(f"\nthe policy will make {args.trips} trip{'s' * (args.trips > 1)} at {args.pace} speed, in about "
                  f"{seconds:.0f} seconds. The end plate moves up to 130 mm to each side,\nabout 200 mm in front of the arm. "
                  "Nothing may be attached to it, and no track may stand on the table.")
        if input("Stand next to the arm, one hand near the power plug. Press Enter to start, or type q to quit: ").strip():
            sys.exit("nothing was moved")
        old_mode, moving = refresh_on(mc), True
        get_upright(mc, arm, brain, angles)
        if args.home:
            moving = False
            print("the arm is upright")
            return
        arm.wake(read(mc.get_angles, six))
        arm.glide(np.degrees(brain.plan[0]), "to the start of the track")
        if input("Press Enter to let the policy play, or type q to quit: ").strip():
            raise Halt("you typed q")
        aims = play(arm, brain, args.pace, args.trips)
        if input("Done. Press Enter to go back to upright: ").strip():
            raise Halt("you typed something else than Enter")
        here = arm.orders[-1][1]
        arm.wake(here)
        arm.glide([0.0] * 5 + [here[5]], "to upright")
        moving = False
    except BaseException as problem:            # everything, including Ctrl+C
        if moving:
            try:
                mc.stop()
            except Exception:                   # the cable came loose, for example
                print("\nthe stop order could not be sent, but without new orders the arm stays where it is")
            reason = "you pressed Ctrl+C" if isinstance(problem, KeyboardInterrupt) else f"{problem or type(problem).__name__}"
            print(f"\nSTOPPED: {reason}\nThe motors are on and hold the arm. Look at it first. Then run this program with --home "
                  "to go back to upright.")
        if not moving or not isinstance(problem, (Halt, KeyboardInterrupt)):
            raise                               # show where in the program it went wrong
    finally:
        if arm.rows and not pretend:
            save(arm)
        if old_mode == 0:
            try:
                mc.set_fresh_mode(0)
            except Exception:
                print("refresh mode could not be switched off again; that does no harm")
        mc._serial_port.close()
        report(arm, brain, aims)


if __name__ == "__main__":
    main()
