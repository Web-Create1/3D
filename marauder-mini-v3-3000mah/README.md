# Marauder Mini v3 case for the JCMK 3000mAh battery

Modified from JCMK's official STLs (justcallmekoko/ESP32Marauder, `mechanical/Marauder Mini v3`).
**Newest: `versions/v5-finger-bays-abs/`** (commit `5307b9d`, on GitHub branch `claude/modest-archimedes-jnq4mw`). It has ready-to-print G-code for the Creality CR-5 Pro H: purple ABS body, black PLA or purple ABS lid. Every older iteration stays in `versions/` and has its own branch.

## Versions (roll back with `git checkout <commit>`, or just use the folder)
| Version | Commit | Folder | What it is |
|---|---|---|---|
| v1-six-hole | `9289ca0` | `versions/v1-six-hole/` | 6 lid screws (4 PCB + 2 extra at USB-end corners) |
| v2-four-screw | `a8d051b` | `versions/v2-four-screw/` | 4 lid screws only, blind screw pockets, SD socket relief |
| v3-pcb-free-sd-access | `1424659` | `versions/v3-pcb-free-sd-access/` | PCB not screwed, M2 screws in corner towers, SD shelf + switch lever, SMAs at X=+-14. Superseded: card sat 7 mm inside the wall |
| v4-sd-bays-m3 | `main` / branch `iteration/v4-sd-bays-m3` | `versions/v4-sd-bays-m3/` | Side bays put SD, switch and 3 side holes at JCMK's original wall; v8-size M3 flat-head screws in corner columns; PCB on pegs, clamped by the lid; battery 3.3 mm toward USB-C; flat end faces |
| v5-finger-bays-abs | `5307b9d` | `versions/v5-finger-bays-abs/` | Bays a fingertip can reach (SD and switch, no pen); 45° roofs at the SMA pockets; no wall under 0.4 mm; fillets, thicker rims; printed M3 screws; ABS/PLA G-code for the CR-5 Pro H with supports only under the bay floors |

## v5 at a glance
See `versions/v5-finger-bays-abs/README.md` for:
- the print guide and how to send the files to the printer
- battery fit
- the ABS strength research with sources, and the orientation study

Checks: 62/64 pass with 2 warnings and 0 fails; G-code 33/33.
- 55.1 x 75.86 x 24.85 mm (3.7 mm taller than v4, which gives fingertip room in the bays)
- JCMK 3000 mAh pack (51 x 51 x 10) fits with 0.75 mm a side, 0.45 mm at each end and 0.5 mm on top
- `sd-card/`: `V5BODYA` (body, purple ABS, 24 g, 4 h 07 m), `V5LIDP` (lid + screws, black PLA, 10 g, 1 h 08 m), `V5LIDA` (lid + screws, purple ABS), `V5ALLA` (everything in purple ABS, 32 g, 5 h 17 m)
- Printed floor-down. 45° tilts were sliced and rejected: at most 0.8 g saved, the part stands on an edge, and layers end up across the case's main bending loads

## v4 at a glance
See `versions/v4-sd-bays-m3/README.md` for the full notes, parts list, print settings and checks (60/60 pass).
- 55.1 x 75.86 x 21.15 mm, lid 3.6 mm (JCMK thickness), screen window and joystick are JCMK's
- microSD, power switch and the 3 right-side holes sit at JCMK's original wall inside two side bays, so they work like stock with the PCB centred
- 4x M3 flat-head screws (Marauder v8 type), 10-12 mm, into 3.0 mm holes in corner columns. No screw goes through the PCB
- Holds the JCMK 3000 mAh pack (10 x 51 x 51) and two SMA bulkheads (WiFi + external GPS) at X=+-14

## v2 design (history)
- Outer width 55.1 mm (original 40.3), inner cavity 52.6 mm for the 10 x 51 x 51 mm pack
- Body 3 mm deeper below the PCB; battery top sits 4.5 mm under the PCB; two low ribs stop the pack sliding
- Exactly 4 lid screws, at the original PCB holes (+-16.51, +-34.29). Each lid hole is a countersunk 2.4 mm through hole
- Each screw goes through the PCB into a blind 1.7 mm pocket in the body post (bottom 6.5 mm above the outer floor, nothing breaks through)
- SMA ports moved from X=7.6 to X=22.3 mm (6.6 mm bore, 8.4 mm AF nut pocket)
- SD cutout filled on the outside; a 2.4 mm deep relief pocket under a 1.2 mm skin keeps room for the SD socket
- Screen window, joystick hole, and 3.6 mm lid thickness are identical to JCMK's original

## Known risks in v2 (fixed in v4 unless noted)
- Wall between each -Z screw pocket and the antenna nut pocket is about 0.8 mm. (Fixed in v4: screws moved, 2.1 mm wall)
- SD card access now means opening the case. (Fixed in v4: side bays)
- Underside component heights of the PCB are unknown, so the 3 mm extra depth is a guess. (Still open)

Scripts: `scripts/build7.py` (v5-finger-bays-abs; builds from the v4 STLs), `screws_v5.py`, `final_check_v5.py`, `slice_v5.py`, `gcode_check_v5.py`, `render_v5.py`; `scripts/build5.py` (v4), `verify5.py`, `render6.py`, `render7.py` (+ `zr/zr.c`, a tiny z-buffer for the previews); `build4.py` (v3), `build3.py` (v2). They need the original JCMK STLs in `orig/` (trimesh, manifold3d, shapely).
