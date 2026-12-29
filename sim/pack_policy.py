"""Pack a trained policy for the real arm: one small file with everything that play_policy.py needs.

What this program does
    1. Takes the network out of a saved policy (a model_*.pt file), and the settings that it learned with.
    2. Adds one track, and the measurements of the arm.
    3. Checks with the arm's 3D shapes that it can get to the track from upright, and back again, without hitting the table or
       itself.
    4. Saves it all as hardware/mycobot/policy_pack.npz. An older file there is replaced.

Why
    The real arm is controlled from a small Python setup of its own, without Isaac Lab (decision D-011). That setup cannot
    read a policy file or run the simulator, but it can do these sums (hardware/mycobot/policy_brain.py).

How to run it (PowerShell). It takes a few seconds and moves nothing.
    cd C:\\dev\\IsaacLab
    uv run --locked python "<this repo>\\sim\\pack_policy.py" <path to model_999.pt>

    The track is the design in buzz_track.py. Add "--show hard" to use one of the five tracks to print instead (easy, medium,
    hard, extra-hard or brutal: show_tracks.py), or "--track 12" to use validation track 12.

Units
    Metres and radians. x points forward from the arm, y to its left, z up.
"""
import argparse
import re
from pathlib import Path

import numpy as np
import torch
from arm_model import JOINT_FRAMES, LIMITS, REPO, overlap, place
from buzz_track import END_MARGIN, POST_R, RING_WIRE_R, STICK, TABLE_Z, TRACK_R, make_plan, track_line
from make_tracks import FILE as TRACKS
from make_tracks import LINE_POINTS
from show_tracks import TRACKS as SHOW
from show_tracks import show_line, show_plan

OUT = REPO / "hardware/mycobot/policy_pack.npz"     # not stored in Git: this program can always remake it
CLOSE_TO_END = 0.003        # the same as in ring_task/track_parts.py
EPS = 0.01                  # rsl_rl adds this to the spread of every input (EmpiricalNormalization)


def read_policy(file: Path) -> dict:
    """Take the network and its settings out of a saved policy.

    Args:
        file: The model_*.pt file. The settings are read from the folder "params" beside it.

    Returns:
        The network's numbers, and the settings that the policy learned with.

    Raises:
        ValueError: If the policy learned with settings that policy_brain.py does not know.
    """
    parts = torch.load(file, map_location="cpu", weights_only=True)["actor_state_dict"]
    settings = (file.parent / "params/env.yaml").read_text(encoding="utf-8")

    def setting(pattern: str) -> str:
        """Find one value in the settings."""
        found = re.search(pattern, settings, re.M)
        if not found:
            raise ValueError(f"{file} has no setting that looks like {pattern}")
        return found.group(1)

    def numbers(name: str) -> np.ndarray:
        """Return one block of the network's numbers."""
        return parts[name].numpy().astype(float)

    look = re.search(r"look_ahead: !!python/tuple\n((?: +- \S+\n)+)", settings)
    pose = re.search(r"joint_pos:\n((?: +joint[1-6]: \S+\n){6})", settings)
    if not look or not pose or "reported_speeds" not in settings:
        raise ValueError(f"{file} learned with other settings than policy_brain.py knows")
    if numbers("mlp.0.weight").shape[1] != 36:
        raise ValueError(f"{file} sees another number of things than policy_brain.py works out")
    ticks = float(setting(r"^decimation: (\d+)")) * float(setting(r"^  dt: (\S+)"))
    return dict(
        name=f"{file.resolve().parent.name}/{file.stem}", learned_hole_mm=float(setting(r"^ +ring_hole_mm: (\S+)$")),
        weights1=numbers("mlp.0.weight"), bias1=numbers("mlp.0.bias"), weights2=numbers("mlp.2.weight"),
        bias2=numbers("mlp.2.bias"), weights3=numbers("mlp.4.weight"), bias3=numbers("mlp.4.bias"),
        mean=numbers("obs_normalizer._mean")[0], spread=numbers("obs_normalizer._std")[0] + EPS,
        decisions=round(1 / ticks), step=float(setting(r"^    scale: (\S+)$")),
        look_ahead=np.array([float(x) for x in re.findall(r"- (\S+)", look.group(1))]),
        normal_pose=np.array([float(x) for x in re.findall(r"joint[1-6]: (\S+)", pose.group(1))]))


def add_track(policy: dict, name: str, line, heading, length, plan) -> dict:
    """Add a track and the arm's measurements to a policy.

    Args:
        policy: What read_policy returned.
        name: What to call the track.
        line: The points of the track.
        heading: The direction of the track at each point.
        length: How long the track is.
        plan: Joint angles that carry the ring along the track. The first row is where the game starts.
    """
    return policy | dict(
        track_name=name, line=np.asarray(line, float), heading=np.asarray(heading, float), length=float(length),
        plan=np.asarray(plan, float), joint_frames=np.array(JOINT_FRAMES), limits=LIMITS, stick=STICK, end_margin=END_MARGIN,
        close_to_end=CLOSE_TO_END, table_z=TABLE_Z, track_r=TRACK_R, wire_r=RING_WIRE_R, post_r=POST_R)


def way_there_is_free(plan) -> bool:
    """Check that the arm can move in a straight blend between upright and the track without hitting the table or itself.

    Args:
        plan: The joint angles along the track. The blend is tried from nine places, because a try can stop anywhere.
    """
    for goal in np.asarray(plan)[np.linspace(0, len(plan) - 1, 9).round().astype(int)]:
        for part in np.linspace(0, 1, 31):
            shapes = place(goal * part)                     # upright is 0 for every joint
            if min(shape[:, 2].min() for shape in shapes[2:]) < 0.005:
                return False
            if any(overlap(shapes[a], shapes[b]) for a in range(7) for b in range(a + 2, 7)):
                return False
    return True


def main() -> None:
    """Read the policy, add the track, check the way there, and save the file."""
    parser = argparse.ArgumentParser(description="Pack a trained policy for the real arm.")
    parser.add_argument("policy", type=Path, help="a model_*.pt file")
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--track", type=int, help="use this validation track (0 to 99) instead of the design in buzz_track.py")
    which.add_argument("--show", choices=list(SHOW), help="use one of the five tracks to print, from show_tracks.py")
    args = parser.parse_args()

    policy = read_policy(args.policy)
    if args.show:
        line, heading, along = show_line(args.show)
        pack = add_track(policy, f"{args.show}, to print", line, heading, along[-1], show_plan(args.show))
    elif args.track is None:
        line, heading, along = track_line(LINE_POINTS)
        pack = add_track(policy, "the design in buzz_track.py", line, heading, along[-1], make_plan())
    else:
        saved = np.load(TRACKS)
        pack = add_track(policy, f"validation track {args.track}",
                         *(saved[f"validation_{name}"][args.track] for name in ("lines", "headings", "lengths", "plans")))
    if not way_there_is_free(pack["plan"]):
        raise SystemExit("The arm cannot get from upright to this track safely. Nothing was saved.")
    np.savez(OUT, **pack)
    print(f"policy   {pack['name']}, learned with a {pack['learned_hole_mm']:g} mm ring")
    print(f"         {pack['decisions']} decisions a second, each joint moves at most {np.degrees(pack['step']):.1f} degrees each time")
    print(f"track    {pack['track_name']}, {pack['length'] * 1000:.0f} mm long")
    print(f"start    {np.degrees(pack['plan'][0]).round(1).tolist()} degrees")
    print(f"the way between upright and the track is free (checked with the arm's 3D shapes)\nsaved    {OUT}")


if __name__ == "__main__":
    main()
