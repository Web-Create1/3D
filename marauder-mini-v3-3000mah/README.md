# Marauder Mini v3 case for the JCMK 3000mAh battery

Modified from JCMK's official STLs (justcallmekoko/ESP32Marauder, `mechanical/Marauder Mini v3`).
Newest work is in `versions/v3-pcb-free-sd-access/` (branch `iteration/v3-pcb-free-sd-access`, not merged to `main` yet). `main` is v2. Older versions stay in `versions/`.

## Versions (roll back with `git checkout <commit>`, or just use the folder)
| Version | Commit | Folder | What it is |
|---|---|---|---|
| v1-six-hole | `9289ca0` | `versions/v1-six-hole/` | 6 lid screws (4 PCB + 2 extra at USB-end corners) |
| v2-four-screw | `a8d051b` (`main`) | `versions/v2-four-screw/` | 4 lid screws only, blind screw pockets, SD socket relief |
| v3-pcb-free-sd-access | branch `iteration/v3-pcb-free-sd-access` | `versions/v3-pcb-free-sd-access/` | PCB not screwed, screws in corner towers, SD + switch + pin access, SMAs at X=+-14 |

## v2 design
- Outer width 55.1 mm (original 40.3), inner cavity 52.6 mm for the 10 x 51 x 51 mm pack
- Body 3 mm deeper below the PCB; battery top sits 4.5 mm under the PCB; two low ribs stop the pack sliding
- Exactly 4 lid screws, at the original PCB holes (+-16.51, +-34.29). Each lid hole is a countersunk 2.4 mm through hole
- Each screw goes through the PCB into a blind 1.7 mm pocket in the body post (bottom 6.5 mm above the outer floor, nothing breaks through)
- SMA ports moved from X=7.6 to X=22.3 mm (6.6 mm bore, 8.4 mm AF nut pocket)
- SD cutout filled on the outside; a 2.4 mm deep relief pocket under a 1.2 mm skin keeps room for the SD socket
- Screen window, joystick hole, and 3.6 mm lid thickness are identical to JCMK's original

## Known risks (not test printed)
- Wall between each -Z screw pocket and the antenna nut pocket is about 0.8 mm. Print with 4+ walls.
- SD card access now means opening the case.
- Underside component heights of the PCB are unknown, so the 3 mm extra depth is a guess.

Scripts: `scripts/build3.py` (v2), `verify3.py`, `verify3b.py`. They need the original JCMK STLs in `orig/` (trimesh, manifold3d, shapely).
