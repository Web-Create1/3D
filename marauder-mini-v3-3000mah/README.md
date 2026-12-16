# Marauder Mini v3 case for the JCMK 3000mAh battery

Modified from JCMK's official STLs (justcallmekoko/ESP32Marauder, `mechanical/Marauder Mini v3`).
**Newest: `versions/v5-reach-bays-printed-screws/`** (on `main` and branch `iteration/v5-reach-bays-printed-screws`). Every older iteration stays in `versions/` and has its own branch.

## Versions (roll back with `git checkout <commit>`, or just use the folder)
| Version | Commit | Folder | What it is |
|---|---|---|---|
| v1-six-hole | `9289ca0` | `versions/v1-six-hole/` | 6 lid screws (4 PCB + 2 extra at USB-end corners) |
| v2-four-screw | `a8d051b` | `versions/v2-four-screw/` | 4 lid screws only, blind screw pockets, SD socket relief |
| v3-pcb-free-sd-access | `1424659` | `versions/v3-pcb-free-sd-access/` | PCB not screwed, M2 screws in corner towers, SD shelf + switch lever, SMAs at X=+-14. Superseded: card sat 7 mm inside the wall |
| v4-sd-bays-m3 | `b19adb5` / branch `iteration/v4-sd-bays-m3` | `versions/v4-sd-bays-m3/` | Side bays put SD, switch and 3 side holes at JCMK's original wall; v8-size M3 flat-head screws in corner columns; PCB on pegs, clamped by the lid; battery 3.3 mm toward USB-C; flat end faces |
| v5-reach-bays-printed-screws | `main` / branch `iteration/v5-reach-bays-printed-screws` | `versions/v5-reach-bays-printed-screws/` | v4 look, 3.8 mm deeper so the bay floors drop and a fingertip reaches the SD card and switch; no supports; printed P4.8x1.8 screws with threaded columns; LAPUTA on the back panel; CR-5 Pro G-code |

## v5 at a glance
See `versions/v5-reach-bays-printed-screws/README.md` for the full notes, print settings and checks (verify 69/69, final check 0 fail).
- 55.1 x 75.86 x 25.0 mm, same v4 look: symmetric side bays, PCB and screen centred, lid 3.6 mm with JCMK's screen window and joystick hole
- Bay floors at Y 3.8 (v4: 9.0), so a fingertip reaches the microSD card (6 poses, stock JCMK 7) and the power switch. No tool needed
- Prints with no supports: the bay floors are bridges between the battery end walls, the SMA ports have teardrop roofs, and the lid switch tab is squared off
- 4 printed screws (P4.8 x 1.8, 90 deg thread) into threaded corner columns. Metal M3 no longer fits
- "LAPUTA" in thin letters across the top of the back panel
- G-code: `gcode-cr5pro/MMv5_case_PLA.gcode` (4 h 43 min) + `MMv5_screws_PLA.gcode` (36 min), PETG versions too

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

Scripts: `scripts/build6.py` (v5), `verify6.py`, `final_check6.py`, `slice6.py`, `render8.py`; `scripts/build5.py` (v4), `verify5.py`, `render6.py`, `render7.py` (+ `zr/zr.c`, a tiny z-buffer for the previews); `build4.py` (v3), `build3.py` (v2). They need the original JCMK STLs in `orig/` (trimesh, manifold3d, shapely).
