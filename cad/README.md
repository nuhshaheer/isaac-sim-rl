# CAD

3D models for the physical parts of the project. All files are in millimetres unless a file's notes say otherwise.

| Folder | Contents | Status |
|---|---|---|
| `lego/` | LEGO Technic reference parts used to design the arm's mount | Local only: downloaded, not made for this project, so Git ignores them |
| `mount/` | The desk mount for the myCobot 280 M5 (D-010) | Built, and tested slowly at full reach on arm B (2026-12-26) |
| `ring/` | The ring on its stick, for the arm's end plate (D-014, D-019) | Both sizes printed. The 30 mm ring plays the real game (2026-12-30) |
| `track/` | The stand for the track: a new bottom half for the mount, two legs with posts, and five rods (D-019). Also the Bambu Studio project for all of these parts | Printed and in use since 2026-12-30: the bottom half, both legs, and the rods Hard, Extra hard and Brutal (EXP-025 to EXP-029). Easy and Medium are not printed as far as recorded |

## `lego/`

| File | Part | Bounding box (mm) |
|---|---|---|
| `technic-friction-pin.stl` | Technic friction pin (connector) | 6.1 × 6.2 × 15.9 |
| `technic-beam-1x5.stl` | Technic beam, 1 × 5 holes (about 8 mm hole pitch) | 39.4 × 7.4 × 7.9 |

The user downloaded both files for free (2026-12-18). Their source and licence are not recorded, so they are not in this
repository.

The sizes were read from the STL files' bounding boxes. Both are binary STL. The arm's underside has a 5 × 5 grid of
Technic pin holes; the joint 6 flange has a 3 × 3 grid of Technic holes and 4 brass threaded inserts
([docs/environment_setup.md](../docs/environment_setup.md) section 9).

## `mount/`

A base with a top plate, a bottom plate and a 24 mm gap between them for the desk clamp. It is two identical halves, so that
each prints flat without supports. The sizes follow Elephant Robotics' own G Base mesh
([docs/environment_setup.md](../docs/environment_setup.md) section 9).

| File | What it is |
|---|---|
| `mycobot-base.sc` | The parametric design (SolidCraft). Edit this one |
| `base-half_print-2x.stl` | One half, 150 × 110 × 16 mm. Print it twice, with the flat outer face on the bed |
| `pin-fit-test.stl` | A test strip with 4.8, 4.9, 5.0 and 5.1 mm pin holes. The notched corner marks the 4.8 mm end |
| `mycobot-base_P1S_5.0mm.3mf` | The Bambu Studio project for a P1S with a 0.4 mm nozzle: plate 1 is the test strip, plate 2 both halves |

**Main parameters (mm):**

| Parameter | Value | Meaning |
|---|---|---|
| `L`, `W`, `H` | 150, 110, 32 | assembled size; each half is `H`/2 |
| `t` | 4 | plate thickness (the original has 2.5) |
| `pitch` | 8 | spacing of the 5 × 5 pin grid |
| `pin_d` | 5.0 | pin hole diameter, chosen by the user on 2026-12-26 (first version: 4.9) |
| `rec_d`, `rec_h` | 6.5, 0.9 | the shallow ring that the pin's collar sits in |
| `bolt_x`, `bolt_y`, `bolt_d` | 61, 38, 3.5 | position and diameter of the four M3 bolt holes |
| `ins_d`, `ins_h` | 4, 6 | eight holes per half for M3 heat-set inserts (optional) |
| `arm_x`, `arm_d` | 22, 4.4 | four holes that line up with plain holes in the arm's base (position estimated from a photo) |

**Print settings in the project:** 0.20 mm layers, 4 walls, 40% gyroid infill, no supports, Generic PLA, Textured PEI plate.
Bambu Studio estimates 6 h 24 min and 177 g for plate 2.

**Assembly** (done by the user, 2026-12-26; the bolt size used was not stated). It needs four M3 × 25 mm socket-head bolts, four M3 nuts and a 2.5 mm hex key:

1. Stand one half with its posts up. Flip the other end to end and set it on top, so the posts touch. Every corner must have a
   round recess on one side and a hexagon on the other.
2. Push a nut into each hexagon, put a bolt in from each round side, and tighten them a little at a time.
3. Push real LEGO Technic friction pins into the top plate from the side with the shallow rings: at least 8, including the
   grid's corners. Press the arm onto them.
4. Clamp the bottom plate to the desk, then test slowly at full reach before any larger motion (D-010).

**To change a size:** open `mycobot-base.sc`, change the parameter, export the half as STL and replace the part in the Bambu
Studio project. The `.stl` and `.3mf` files do not update by themselves.

## `ring/`

One part: a 40 mm or 30 mm ring, an 8 mm stick and a round holder plate that LEGO Technic pins hold on the arm's end plate.

| File | What it is |
|---|---|
| `ring-and-stick.sc` | The parametric design (SolidCraft). Edit this one |
| `ring-40mm.stl`, `ring-30mm.stl` | The part with a 40 mm and with a 30 mm hole, measured with the copper tape on. Print one, standing on its plate |

| Parameter | Value | Meaning |
|---|---|---|
| `ring_hole` | 40 | the hole with the tape on. For a 20 mm ring: set 20 and export again |
| `tape` | 0.15 | tape on one side, with some overlap (a guess). The printed hole is twice this wider |
| `metal` | 4 | thickness of the ring with the tape on |
| `ring_c` | 78.3 | from the arm's end plate to the middle of the ring. **Do not change it:** the policy was trained with it |
| `pin_d`, `rec_d`, `rec_h`, `plate_h` | 5.0, 6.5, 0.9, 7.1 | pin holes as in the mount |
| `m2_d` | 2.6 | four optional holes for screws into the end plate's brass inserts. Their places come from the maker's 3D model, not from a measurement |

**The plate fits on in four directions, and two of them are right** (half a turn apart). With the arm at the start of the track the ring must stand straight across the rod. In the other two it lies along
the rod. Mark the plate and the end plate with a pen. On the real arm the end plate itself is about 45 degrees off, which `play_policy.py` corrects; so judge the ring only when that
program has moved the arm to the start (D-020). **Take the ring off before folding the arm:** in the 3D models it comes within 0.2 to 0.3 mm of the arm.

A small 45 degree **brace** joins the stick to the ring (added 2026-12-29). It makes the thinnest place stronger, and the ring needs less support while printing. Copper
tape cannot be wound around the ring where the brace is, so put one long strip around the inside of the hole there and fold its edges outwards.

## `track/`

The user's idea (2026-12-28): the mount gets a new bottom half with a U-shaped slot in each front corner. A leg with a post slides into each slot, and the
corner screw clamps the top half, the leg and the bottom half together, into a nut underneath. The track is a separate rod that lifts out.

| File | What it is |
|---|---|
| `buzz-wire-stand.sc` | The parametric design of the bottom half and the legs (SolidCraft), made from `mount/mycobot-base.sc`. Edit this one |
| `bottom-half-with-slots.stl` | Replaces the old bottom half, same outside size. Print it with the flat face down, no supports |
| `leg-left.stl`, `leg-right.stl` | The legs with their posts: 105 × 128 × 116 mm. Left is the arm's left. Print standing up; only the thin end needs supports |
| `rod-*.stl` | The five tracks, 5.8 mm thick before the tape. Easy lies flat and needs no supports, the other four do. They fit a 256 mm bed only as turned in the file |
| `buzz-wire_P1S.3mf` | The Bambu Studio project with every part of the ring and the track on eight plates ("The eight plates" below) |
| `fit-test-*.stl` | Four small test pieces: a corner with its slot, the end of a leg, the top of a post and the end of a rod. Printed once on 2026-12-29, no longer in the print project |
| `build_rods.py` | Makes the rods from the numbers in [sim/show_tracks.py](../sim/show_tracks.py), which the policy gets too. Never edit a rod by hand |
| `check_stand.py` | Puts the files together around the arm's 3D model and measures the smallest spaces along all five tracks. Run it after every change |

| Parameter | Value | Meaning |
|---|---|---|
| `track_h` | 110 | height of the middle of the track above the table. Confirmed with a ruler on 2026-12-30, to about 1 mm (environment_setup.md section 9) |
| `slot_w`, `leg_w` | 18.2, 18 | the slot is 0.1 mm wider than the leg on each side (18.4 in the first fit test) |
| `slot_h` | 8 | depth of the slot, and thickness of the leg's end |
| `track_r` | 200 | distance of the posts from the arm's middle. The legs' direction does not follow it by itself |
| `block_w` | 8.4 | channel for the rod's 8 mm end block with tape on it (8.6 in the first fit test) |

**Screws:** the two front M3 × 25 screws now both go in from the top, with their nuts in the new bottom half. On the left one the head sits in the top half's
hexagon. The two back screws stay as they were. Each rod needs two short M3 screws (8 to 12 mm) and two M3 nuts in the posts. The screw presses on the rod's copper
tape, so the wire to the Arduino can go under its head.

**The rod's flat side goes down,** onto the floor of the channel. The end block is 8 mm wide but only 7 mm high: rolled a quarter turn it also goes in, but then it is 1 mm
looser and sticks out at the top.

**First fit test (the user, 2026-12-29, two photos):** the M3 screws go in. The user asked for a tighter rod end and a slightly tighter leg end. In the photo the rod end was
rolled a quarter turn, so most of its play (about 1.7 mm, measured in the photo) came from that. Flat side down it was 0.6 mm; now it is 0.4 mm, without tape. A third photo
shows it flat side down in the first holder: the screw presses it against the far wall, and about 1 mm of gap is left on the screw's side (measured in the photo, part of it
the viewing angle). **The user decided not to test again** and to print the real parts, so the
new sizes were first tried with the real parts: on 2026-12-30 everything went together, with copper tape on the rods. How tight it is was not recorded. If a leg is too tight for its slot, sand the leg, not the base.

**A rod also goes in turned over, with its ends swapped** (it happened with Hard on 2026-12-30). Mark the end that belongs on the arm's right.

**Putting a rod in:** the ring is closed, so the rod must go through it. `play_policy.py` waits for Enter twice: with the arm at the start of the track (put the rod
through the ring and into the posts), and at the end (take it out before the arm goes back to upright). After a stop, take the rod out before `--home`.
With `--stay` the arm goes straight to the start, and the rod can stay in between laps; the program says when it must come out.

**Checked (2026-12-28, and again with the ring's brace on 2026-12-29), by calculation only:** every volume agrees with a separate calculation; no parts overlap; screws,
nuts and rod ends fit; `check_stand.py` finds at least 7.9 mm between the ring and the stand (with the tighter channel) and 29 mm between the arm and any part. **Not checked:** the strength of the posts and the slot joint, and the printed
sizes. On the real arm the stand held through 31 laps (2026-12-30).

### The eight plates

Open `buzz-wire_P1S.3mf` in Bambu Studio and choose a plate at the bottom or right. Press "Slice plate", then "Print plate". Never "Print all". Printed so far: 1, 2, 3, 6, 7 and 8.
Times and weights are Bambu Studio's estimates for the user's P1S (0.4 mm nozzle, Generic PLA, Textured PEI plate), sliced on 2026-12-29 without warnings.

| Plate | What is on it | Time | Filament |
|---|---|---|---|
| 1 | Bottom half with the slots. **Print first** | 3 h 19 min | 86 g |
| 2 | Rings, 40 and 30 mm | 1 h 53 min | 27 g |
| 3 | Both legs | 3 h 54 min | 98 g |
| 4 | Rod Easy | 24 min | 11 g |
| 5 | Rod Medium | 1 h 2 min | 16 g |
| 6 | Rod Hard | 1 h 12 min | 19 g |
| 7 | Rod Extra hard | 1 h 22 min | 22 g |
| 8 | Rod Brutal | 1 h 7 min | 18 g |

- **Settings in the project:** 0.20 mm layers. Bottom half and legs: 4 walls, 40% gyroid infill, like the mount. Rings: 5 walls. Rods: solid, 6 walls.
- **Supports, already set:** under the thin end of each leg, inside the top of each ring's hole (a box in the project marks the place), and under the four wavy rods.
  They are set for each part, so the project's main support setting stays off. Do not use "Auto orient": every part already lies as intended.
  Remove the supports completely from the rods and from the inside of the rings: a leftover bump there would be a touch.
- **After a change to a part**, replace it in the project too. The `.3mf` file does not update by itself.

## What the simulation needs from the ring and the track

The simulation uses the sizes at the top of [sim/buzz_track.py](../sim/buzz_track.py): the ring's centre is 80 mm from the model's `flange` frame (about
78.3 mm from the flange's outermost face), and the track is 6 mm thick. The size of the hole is a setting. Of the real ones, still to measure and record (TODO P0-hardware):

- the ring's inside width and thickness, and where its centre sits relative to the centre of the flange face (x, y, z)
- the printed mass of the ring and stick, well under the arm's 250 g payload
- the screws that hold it, and that it has no play
- the track's shape: it must come from the same numbers as the simulated track, because the policy cannot see it

The design rules and the "Done when" criteria are in [TODO.md](../TODO.md), P0-hardware.

Photos of the arm used for these designs are kept locally in `hardware/mycobot/photos/`, which Git ignores.
