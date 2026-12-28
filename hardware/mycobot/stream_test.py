"""Stream test ("test 3"): how far does the real arm lag behind a stream of orders? THE ARM MOVES: joint 6 only, 10 degrees,
or up to 30 degrees and three times as fast with the word "fast".

What this program does
    It lets joint 6 (the round end plate) swing slowly between where it is now and 10 degrees further, like a wave. It does
    not send one order per swing. It sends many tiny orders a second, each a little further along the wave, because that is
    how the trained policy will move the arm. Before every order it asks the arm where it is. It plays the same 8 waves of 2
    seconds at several paces: 10, 15 and 20 orders a second. Every message is saved in hardware/mycobot/measurements/.

Why
    delay_test.py measured single orders from standing still: 140 to 225 milliseconds until we see a movement. The policy
    never plays like that. This measures the delay while the orders keep coming, which is the number that the simulation
    needs (sim/ring_task/arm_errors.py).
    The first run (2026-12-28) used 30 orders a second, the pace of the policy until then. That was too much for the arm: it
    never answered about half of the questions, and gave no receipt for about 4 in 10 orders. So now we look for a pace that
    it can keep up with. The slowest pace comes first, because a pace that is too fast can end the test. The next runs showed
    that up to 23 a second work, also when every order names all six joints as the policy's orders do, and that at 24 the
    arm starts to miss questions. The policy now uses 20.
    Those waves were slow, at most 16 degrees a second. In the simulation the trained policy (EXP-016) turned a joint at up
    to 42. "fast" finds out whether the arm still keeps up then, and whether the delay stays the same. It did, on 2026-12-28.

How to run it (PowerShell, from the project's main folder). Stand next to the arm, one hand near the power plug, with nothing
attached to the end plate.
    C:\\dev\\mycobot-venv\\Scripts\\python.exe -I hardware\\mycobot\\stream_test.py COM5
        plays at 10, 15 and 20 orders a second
    ... stream_test.py COM5 12 30       plays at the paces that you name, from 5 to 30
    ... stream_test.py COM5 15 20 all   the same, but every order names all six joints, as the policy's orders will.
                                        The other five are told to stay where they are; they may twitch by up to a degree.
    ... stream_test.py COM5 fast        the faster test: 20 orders a second to all six joints, with waves of 10, 20 and then 30
                                        degrees. A wave always takes 2 seconds, so a bigger wave is a faster one: at most 16,
                                        31 and 47 degrees a second. The arm gets a higher speed setting, 35 instead of 15.

How it stays safe
    Only joint 6 is told to move. It spins the end plate in place and moves no weight outward, no faster than 16 degrees a
    second, or 47 with "fast", which starts with the smallest wave. The program checks the arm first and waits for you to
    press Enter. It tells the arm to stop when
        - no answer has come for one second,
        - joint 6 leaves the wave's range, or another joint moves by more than 2 degrees,
        - anything goes wrong in the program, or you press Ctrl+C.

How the delay is worked out, in two ways
    Seen late     For every answer that shows a new angle: how long ago did we order that angle? This is simple, and it is
                  what a policy would notice. It includes the little bit that the arm always stays behind.
    Shifted wave  The arm draws the same wave as our orders, only later. The program shifts the wave of orders in time
                  until it fits the answers best. In the same sum it works out how many degrees the arm stays behind on the
                  side it comes from (0.6 in delay_test.py). This is only right if the delay is always about the same.
    The program also prints how fast joint 6 really turned. Much slower than the wave means that the arm cannot keep up. Much
    faster means that it stands still and then jumps. Small jerks between two answers do not show up in the numbers, so
    watch the end plate too.

Words used below
    Order         A command from the computer to the arm: "turn joint 6 to this angle".
    Question      A message that asks the arm for its six joint angles. The reply is an answer.
    Receipt       A short message from the arm: "I have your order".
    Speed setting A number from 1 to 100 in every order: how fast the arm may turn to get there. 15 gave 26 degrees a second.
    Round         One question, one answer, one order. The policy calls this a decision, and makes 20 a second.
    Millisecond   A thousandth of a second (ms).
    Refresh mode  A setting of the arm. On: a new order replaces the old one. Off: orders wait in a line, and the arm would
                  fall further and further behind. The program switches it on, and sets it back at the end.
"""
import csv
import sys
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple

import numpy as np
from pymycobot import MyCobot280

JOINT = 6
SWING_DEG = 10.0            # how far the wave goes, from one side to the other
SPEED = 15                  # pymycobot speed, 1-100; the same as in delay_test.py, where it gave 26 degrees per second
WAVE_S, WAVE_COUNT = 2.0, 8     # seconds for one wave, there and back, and how many waves at each pace
PACES = (10, 15, 20)        # orders a second, unless you name others
DECISIONS = 20              # the policy decides 20 times a second
DECISION_MS = 1000 / DECISIONS
FAST_SWINGS_DEG = (10.0, 20.0, 30.0)    # how far the waves go in the faster test, smallest and slowest first
FAST_SPEED = 35             # its speed setting. It was enough for 47 degrees per second (2026-12-28). If speed grows in step
                            # with the setting, it gives about 61 (not measured). The policy may order up to 57: 0.05
                            # radians, 20 times a second
ANSWER_WAIT_S = 0.025       # wait at least this long for an answer before the order goes out (normal is 0.013) ...
ANSWER_WAIT_PART = 0.4      # ... and at a slow pace, up to this part of the round
SILENCE_S = 1.0             # stop the arm when no answer has come for this long
LISTEN_S = 5.0              # after such a stop, keep asking for this long to see when the arm answers again
OTHER_JOINTS_DEG = 2.0      # the other joints get no orders, so they may not move more than this
OUTSIDE_DEG = 3.0           # how far joint 6 may be outside the wave's range
LIMIT_DEG = 170.0           # joint 6 may turn to 180; stay clear of that
MAX_TEMP_C = 55             # do not start with a hot motor
LONGEST_DELAY_MS = 800      # the longest delay to look for
SKIP_DEG = 2.0              # leave out answers from this far after each turn; must be more than twice what the arm stays behind
FOLDER = Path(__file__).resolve().parent / "measurements"       # where the messages are saved

# What the messages look like: two start bytes, a length, the kind of message, its contents, one end byte.
ANGLES = 0x20                                               # the kind number for "joint angles"
ORDERS = (0x21, 0x22)                                       # the kind numbers for "turn one joint" and "turn all joints"
QUESTION = bytes([0xFE, 0xFE, 0x02, ANGLES, 0xFA])          # "where are you?"

# Safety: stop right here if somebody changes the numbers above to something risky.
assert JOINT == 6 and 0 < SWING_DEG <= 15 and SPEED <= 15, "this program only makes small, slow turns with joint 6"
assert np.pi * SWING_DEG / WAVE_S <= 20, "the wave is too fast for this speed setting"
assert max(FAST_SWINGS_DEG) <= 30 and FAST_SPEED <= 35, "the faster test goes too far, or its speed setting is too high"
assert np.pi * max(FAST_SWINGS_DEG) / WAVE_S <= 50, "the waves of the faster test are too fast"


class ArmSilent(Exception):
    """Raised when the arm has not answered for too long."""


class Waves(NamedTuple):
    """One set of waves to play.

    Attributes:
        pace: How many orders to send in a second.
        swing: How far the wave goes, from one side to the other, in degrees.
        speed: The speed setting that goes with every order, 1 to 100.
    """

    pace: int
    swing: float
    speed: int

    def fastest(self) -> float:
        """Return the highest speed that the wave asks for, halfway between its two sides, in degrees a second."""
        return np.pi * self.swing / WAVE_S


class Line:
    """Our own way of talking to the arm. It never waits long, and it writes down every message.

    pymycobot waits about 215 ms when a question gets no answer. In that time a policy would have to make six decisions
    without knowing where the arm is.
    """

    def __init__(self, port):
        """Start with an empty notebook.

        Args:
            port: The open USB connection.
        """
        self.port, self.bytes, self.notes = port, bytearray(), []
        self.wave, self.zero, self.patience = "", time.perf_counter(), ANSWER_WAIT_S

    def start_wave(self, name: str, round_s: float) -> None:
        """Begin a new part of the notes and set its clock to zero.

        Args:
            name: What to call this part in the saved file.
            round_s: How long one round takes, in seconds.
        """
        self.wave, self.zero = name, time.perf_counter()
        self.patience = max(ANSWER_WAIT_S, ANSWER_WAIT_PART * round_s)

    def now(self) -> float:
        """Return the seconds since the start of this wave."""
        return time.perf_counter() - self.zero

    def note(self, what: str, value="") -> None:
        """Write one line into the notes.

        Args:
            what: "plan", "asked", "answer", "no answer", "order", "receipt", "other message" or "stop".
            value: The angle of joint 6, or the contents of another message.
        """
        self.notes.append((self.wave, f"{self.now() * 1000:.1f}", what, value))

    def messages(self) -> list[bytes]:
        """Collect what has arrived by now, and cut it into complete messages."""
        waiting = self.port.in_waiting
        if waiting:
            self.bytes += self.port.read(waiting)
        found = []
        while len(self.bytes) >= 3:
            length = self.bytes[2]
            if self.bytes[:2] != b"\xfe\xfe" or not 2 <= length <= 30:
                del self.bytes[0]                   # not the start of a message: try from the next byte
            elif len(self.bytes) < 3 + length:
                break                               # the rest is still on its way
            elif self.bytes[2 + length] != 0xFA:
                del self.bytes[0]
            else:
                found.append(bytes(self.bytes[:3 + length]))
                del self.bytes[:3 + length]
        return found

    def latest_angles(self):
        """Look through the new messages for joint angles.

        Returns:
            The six angles in degrees from the newest answer, or None if there is none.
        """
        angles = None
        for message in self.messages():
            if message[3] == ANGLES and len(message) == 17:
                angles = [int.from_bytes(message[i:i + 2], "big", signed=True) / 100 for i in range(4, 16, 2)]
                self.note("answer", f"{angles[JOINT - 1]:.2f}")
            else:
                self.note("receipt" if message[3] in ORDERS else "other message", message.hex(" "))
        return angles

    def ask(self):
        """Ask for the angles once, and wait a short time.

        Returns:
            The six angles in degrees, or None if no answer came in time.
        """
        late = self.latest_angles()                 # an answer to the question before, if it came too late for its round
        self.bytes.clear()
        self.port.write(QUESTION)
        self.note("asked")
        end = time.perf_counter() + self.patience
        while time.perf_counter() < end:
            angles = self.latest_angles()
            if angles:
                return angles
            time.sleep(0.0005)
        self.note("no answer")
        return late


def check_arm(mc) -> list[float]:
    """Make sure that it is safe to move, or end the program.

    Args:
        mc: The connection to the arm.

    Returns:
        The six joint angles now.
    """
    angles, temps = mc.get_angles(), mc.get_servo_temps()
    print(f"angles: {angles}\nmotor temperatures: {temps}")
    if not (isinstance(angles, list) and len(angles) == 6 and isinstance(temps, list) and len(temps) == 6):
        sys.exit("the arm did not answer properly; not moving")
    if mc.is_all_servo_enable() != 1:
        sys.exit("not all motors are switched on; not moving")
    if max(temps) > MAX_TEMP_C:
        sys.exit(f"a motor is warmer than {MAX_TEMP_C} degrees; let the arm cool down first")
    return angles


def play_waves(mc, line: Line, start: list[float], waves: Waves, way: int, all_joints: bool) -> None:
    """Send one set of waves, and watch the arm.

    Args:
        mc: The connection to the arm, used for the orders.
        line: Our own connection to the arm, used for the questions.
        start: The six joint angles before the first wave.
        waves: The pace, the size and the speed setting.
        way: 1 to turn towards larger angles first, -1 to turn the other way.
        all_joints: True to name all six joints in every order. Only joint 6 gets a new angle.
    """
    home, swing, round_s = start[JOINT - 1], way * waves.swing, 1 / waves.pace
    low, high = min(home, home + swing) - OUTSIDE_DEG, max(home, home + swing) + OUTSIDE_DEG
    heard = 0.0                                     # when the last answer came
    for number in range(round(WAVE_COUNT * WAVE_S / round_s) + 1):
        late = None
        while line.now() < number * round_s:        # every round starts on the beat, even if the last one was slow
            late = line.latest_angles() or late     # meanwhile, note when the receipt comes in
            time.sleep(0.0005)
        angles = line.ask() or late
        if angles:
            heard = line.now()
            moved = max(abs(a - b) for joint, (a, b) in enumerate(zip(angles, start), 1) if joint != JOINT)
            if moved > OTHER_JOINTS_DEG or not low <= angles[JOINT - 1] <= high:
                raise RuntimeError(f"the arm is somewhere unexpected: {angles}")
        elif line.now() - heard > SILENCE_S:
            raise ArmSilent
        # The wave starts and ends standing still at home: 0 at the start, the full swing halfway, 0 again at the end.
        target = home + swing * (1 - np.cos(2 * np.pi * number * round_s / WAVE_S)) / 2
        # "_async" sends the order once and does not wait for a receipt.
        if all_joints:
            mc.send_angles([*start[:JOINT - 1], round(float(target), 2)], waves.speed, _async=True)
        else:
            mc.send_angle(JOINT, round(float(target), 2), waves.speed, _async=True)
        line.note("order", f"{target:.2f}")


def listen(line: Line) -> None:
    """After a silence, keep asking without moving, to see when the arm answers again.

    Args:
        line: Our own connection to the arm.
    """
    answers = [float(ms) for wave, ms, what, _ in line.notes if wave == line.wave and what == "answer"]
    quiet_since, end = (answers[-1] / 1000 if answers else 0.0), line.now() + LISTEN_S
    while line.now() < end:
        if line.ask():
            print(f"the arm answered again; it was silent for {line.now() - quiet_since:.1f} seconds")
            return
        time.sleep(DECISION_MS / 1000)
    print(f"the arm did not answer for another {LISTEN_S:.0f} seconds. Switch it off and on before the next test.")


def fit_delay(orders: np.ndarray, answers: np.ndarray):
    """Shift the wave of orders in time until it fits the answers best.

    Args:
        orders: Two columns: when each order was sent (ms), and its angle.
        answers: Two columns: when each answer arrived (ms), and its angle.

    Returns:
        The delay in ms, how many degrees the arm stays behind on the side it comes from, and how far the answers are from
        the shifted wave on average (degrees). Or None if there are too few answers.
    """
    # For every order: which way the wave was going (1 or -1), and how far it had come since it last turned around.
    way, travelled, turned_at = np.zeros(len(orders)), np.zeros(len(orders)), orders[0, 1]
    for i in range(1, len(orders)):
        step = orders[i, 1] - orders[i - 1, 1]
        way[i] = np.sign(step) or way[i - 1]
        if way[i] != way[i - 1]:
            turned_at = orders[i - 1, 1]
        travelled[i] = abs(orders[i, 1] - turned_at)
    answers = answers[answers[:, 0] > 1000]         # skip the first second, in which the arm still has to catch up
    best = None
    for delay in range(LONGEST_DELAY_MS + 1):
        then = answers[:, 0] - delay
        last = np.searchsorted(orders[:, 0], then).clip(0, len(orders) - 1)
        # Just after a turn the arm waits until the wave has passed it on the other side. Leave those answers out.
        use = (travelled[last] > SKIP_DEG) & (then > 0) & (then < orders[-1, 0])
        if use.sum() < 30:
            return None
        ordered = np.interp(then[use], orders[:, 0], orders[:, 1])
        columns = np.stack([-way[last[use]], np.ones(use.sum())], axis=1)
        gap = answers[use, 1] - ordered
        (behind, shift), *_ = np.linalg.lstsq(columns, gap, rcond=None)
        error = float(np.sqrt(np.mean((gap - columns @ (behind, shift)) ** 2)))
        if best is None or error < best[2]:
            best = (delay, float(behind), error)
    return best


def seen_late(orders: np.ndarray, answers: np.ndarray) -> np.ndarray:
    """For every answer that shows a new angle, work out how long ago that angle was ordered.

    Args:
        orders: Two columns: when each order was sent (ms), and its angle.
        answers: Two columns: when each answer arrived (ms), and its angle.

    Returns:
        The times in ms.
    """
    late = []
    for (_, before), (now, angle) in zip(answers, answers[1:]):
        way = np.sign(angle - before)
        if way == 0 or now < 1000:                  # nothing new, or still in the first second
            continue
        past = orders[(orders[:, 0] < now) & (orders[:, 0] > now - 750 * WAVE_S)]       # not the wave before this one
        a, b = past[:-1], past[1:]
        # Find the last moment at which the wave of orders passed this angle while going the same way.
        passed = np.flatnonzero(((a[:, 1] - angle) * (b[:, 1] - angle) <= 0) & (np.sign(b[:, 1] - a[:, 1]) == way))
        if len(passed):
            (t1, y1), (t2, y2) = a[passed[-1]], b[passed[-1]]
            late.append(now - (t1 + (t2 - t1) * (angle - y1) / (y2 - y1)))
    return np.array(late)


def fastest_seen(answers: np.ndarray) -> float:
    """Return the highest speed of joint 6 that the answers show, in degrees a second.

    Each speed is taken over at least a tenth of a second. Over a shorter time, a small error in an angle would look like speed.

    Args:
        answers: Two columns: when each answer arrived (ms), and its angle.
    """
    before = np.searchsorted(answers[:, 0], answers[:, 0] - 100, side="right") - 1      # the last answer at least 100 ms older
    now = np.flatnonzero(before >= 0)
    change = answers[now] - answers[before[now]]
    return float(np.abs(change[:, 1] / change[:, 0]).max() * 1000)


def report(notes: list, name: str, waves: Waves):
    """Print what one set of waves showed.

    Args:
        notes: All the notes.
        name: The name of the set to look at.
        waves: What was played in it.

    Returns:
        One line for the summary at the end, or None if there was too little to look at.
    """
    mine = [(float(ms), what, value) for wave, ms, what, value in notes if wave == name]
    count = Counter(what for _, what, _ in mine)
    orders = np.array([(ms, float(value)) for ms, what, value in mine if what == "order"])
    answers = np.array([(ms, float(value)) for ms, what, value in mine if what == "answer"])
    if len(orders) < 40 or len(answers) < 40:
        print(f"\n{name}: too few messages to say anything")
        return None
    in_time = count["asked"] - count["no answer"]
    never, ignored = 100 * (1 - len(answers) / count["asked"]), 100 * (1 - count["receipt"] / len(orders))
    print(f"\n{name}: {len(orders)} orders, {ignored:.0f}% without a receipt; {count['other message']} other messages")
    longest = np.diff(np.append(answers[:, 0], mine[-1][0])).max()
    print(f"  {count['asked']} questions: {in_time} answered in time, {len(answers) - in_time} answered late, "
          f"{never:.0f}% never answered; the longest wait for news was {longest:.0f} ms")
    receipts = np.array([ms for ms, what, _ in mine if what == "receipt"])
    if len(receipts):
        order_before = orders[np.searchsorted(orders[:, 0], receipts).clip(1) - 1, 0]
        middle, slow = np.percentile(receipts - order_before, (50, 95))
        print(f"  a receipt came {middle:.0f} ms after the order (median), 95% within {slow:.0f} ms")
    pace = np.diff(orders[:, 0])
    print(f"  time between two orders: median {np.median(pace):.0f} ms, longest {pace.max():.0f} ms")
    print(f"  joint 6 turned at up to {fastest_seen(answers):.0f} degrees a second; "
          f"the wave asked for up to {waves.fastest():.0f}")
    late, fit = seen_late(orders, answers), fit_delay(orders, answers)
    if len(late) < 20 or fit is None:
        print("  too few new angles to work out a delay")
        return None
    low, middle, high = np.percentile(late, (10, 50, 90))
    print(f"  SEEN LATE: the angles we saw had been ordered {middle:.0f} ms before (median); "
          f"8 out of 10 between {low:.0f} and {high:.0f} ms")
    delay, behind, error = fit
    # A fast wave turns a tiny difference in time into a larger angle, so allow more on a bigger wave: 0.2 degrees on one of 10.
    verdict = "this can be trusted" if error < 0.02 * waves.swing else "do NOT trust this line: the delay keeps changing"
    print(f"  shifted wave: {delay} ms late, and {behind:.2f} degrees behind on top of that. "
          f"The answers are {error:.2f} degrees off on average, so {verdict}")
    return f"{name:24s} {ignored:9.0f}% {never:14.0f}% {middle:12.0f} ms {low:9.0f} to {high:.0f} ms"


def main() -> None:
    """Check the arm, play every set of waves, save the messages and print the delays."""
    port = sys.argv[1] if len(sys.argv) > 1 else "COM5"
    words = sys.argv[2:]
    if words == ["fast"]:
        all_joints = True
        plan = [Waves(DECISIONS, swing, FAST_SPEED) for swing in FAST_SWINGS_DEG]
        sets = {f"{waves.swing:.0f} deg, up to {waves.fastest():.0f} deg/s": waves for waves in plan}
    elif "fast" in words:
        sys.exit('"fast" always uses 20 orders a second to all six joints, so it goes alone; nothing was moved')
    else:
        all_joints = "all" in words
        paces = sorted([int(word) for word in words if word != "all"] or PACES)
        sets = {f"{pace} a second": Waves(pace, SWING_DEG, SPEED) for pace in paces}
    if not all(5 <= waves.pace <= 30 for waves in sets.values()):
        sys.exit("a pace must be from 5 to 30 orders a second; nothing was moved")
    mc = MyCobot280(port, 115200)
    time.sleep(0.5)                                 # give the connection a moment to settle
    line, old_mode, moving = Line(mc._serial_port), None, False
    try:
        start = check_arm(mc)
        home = start[JOINT - 1]
        widest, fastest = max(waves.swing for waves in sets.values()), max(waves.fastest() for waves in sets.values())
        way = 1 if home + widest <= LIMIT_DEG else -1
        print(f"\njoint 6 will swing between {home:.1f} and {home + way * widest:.1f} degrees for about "
              f"{len(sets) * (WAVE_S * WAVE_COUNT + 1):.0f} seconds, at up to {fastest:.0f} degrees a second. "
              f"{'The other joints are told to stay where they are.' if all_joints else 'Nothing else moves.'}")
        if input("Stand next to the arm. Press Enter to start, or type q to quit: ").strip():
            sys.exit("nothing was moved")
        mode = mc.get_fresh_mode()
        if mode not in (0, 1):
            sys.exit(f"the arm did not say whether refresh mode is on (it answered {mode}); nothing was moved")
        old_mode = mode
        print(f"refresh mode was {'on' if mode else 'off'}")
        if mode == 0:
            mc.set_fresh_mode(1)
            if mc.get_fresh_mode() != 1:
                sys.exit("refresh mode could not be switched on; nothing was moved")
        moving = True
        for name, waves in sets.items():
            print(f"{name}: {WAVE_COUNT} waves of {WAVE_S:.0f} seconds ...")
            line.start_wave(name, 1 / waves.pace)
            line.note("plan", f"{waves.pace} orders a second, {waves.swing:.0f} degrees, speed setting {waves.speed}, "
                              f"{'all joints' if all_joints else 'joint 6 only'}")
            play_waves(mc, line, start, waves, way, all_joints)
            time.sleep(1.0)                         # let the arm come to rest before the next set
        moving = False
        end = mc.get_angles()
        print(f"joint 6 started at {home:.2f} and ended at {end[JOINT - 1] if isinstance(end, list) else '?'} degrees")
    except ArmSilent:
        mc.stop()
        line.note("stop")
        print(f"\nNO ANSWER FOR {SILENCE_S} SECONDS: told the arm to stop. Still listening ...")
        listen(line)
    except BaseException as problem:                # any other error, including Ctrl+C
        if moving:
            mc.stop()
            line.note("stop")
            print(f"\ntold the arm to stop ({type(problem).__name__})")
        raise
    finally:
        if line.notes:                              # save first: if the cable came loose, the lines below fail
            FOLDER.mkdir(exist_ok=True)
            file = FOLDER / time.strftime("stream_test_%Y-%m-%d_%H-%M-%S.csv")
            with file.open("w", newline="", encoding="utf-8") as out:
                csv.writer(out).writerows([("wave", "time_ms", "what", "value"), *line.notes])
            print(f"saved {len(line.notes)} messages in {file}")
        if old_mode == 0:
            mc.set_fresh_mode(0)
            restored = mc.get_fresh_mode() == 0
            print("refresh mode is off again" if restored else "could not confirm that refresh mode is off again")
        mc._serial_port.close()

    lines = [report(line.notes, name, waves) for name, waves in sets.items() if any(note[0] == name for note in line.notes)]
    print("\nwaves                    no receipt   never answered   seen late      8 out of 10")
    for text in filter(None, lines):
        print(text)


if __name__ == "__main__":
    main()
