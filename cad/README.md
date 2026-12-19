# CAD

3D models for the physical parts of the project. All files are in millimetres unless a file's notes say otherwise.

| Folder | Contents | Status |
|---|---|---|
| `lego/` | LEGO Technic reference parts used to design the arm's mount | Local only: downloaded, not made for this project, so Git ignores them |
| `mount/` | The desk mount for the myCobot 280 M5 (D-010) | Planned: the user is designing it |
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

## What the simulation needs from the tip

The tip becomes part of the robot model (URDF) used for training. When it is designed, record:

- the mesh, exported as STL or OBJ, with its units
- where the point sits relative to the centre of the flange face (x, y, z); on joint 6's axis is best
- its printed mass (the slicer's estimate), well under the arm's 250 g payload
- the screws that hold it, and that it has no play

The design rules and the "Done when" criteria are in [TODO.md](../TODO.md), P0-hardware.

Photos of the arm used for these designs are kept locally in `hardware/mycobot/photos/`, which Git ignores.
