# CAD

3D models for the physical parts of the project. All files are in millimetres unless a file's notes say otherwise.

| Folder | Contents | Status |
|---|---|---|
| `lego/` | LEGO Technic reference parts used to design the arm's mount | Local only: downloaded, not made for this project, so Git ignores them |
| `mount/` | The desk mount for the myCobot 280 M5 (D-010) | Built, and tested slowly at full reach on arm B (2026-12-26) |
| `tip/` | The pointer tip for the joint 6 flange (D-012) | Planned: the user is designing it |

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

## What the simulation needs from the tip

The tip becomes part of the robot model (URDF) used for training. When it is designed, record:

- the mesh, exported as STL or OBJ, with its units
- where the point sits relative to the centre of the flange face (x, y, z); on joint 6's axis is best
- its printed mass (the slicer's estimate), well under the arm's 250 g payload
- the screws that hold it, and that it has no play

The design rules and the "Done when" criteria are in [TODO.md](../TODO.md), P0-hardware.

Photos of the arm used for these designs are kept locally in `hardware/mycobot/photos/`, which Git ignores.
