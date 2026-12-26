# Marauder Mini v3 case for the JCMK 3000mAh battery

Modified from JCMK's official STLs (justcallmekoko/ESP32Marauder, `mechanical/Marauder Mini v3`).
**Newest: v6, a capital I in purple ABS with printed screws and G-code for the Creality CR-5 Pro H.** Start with [`versions/v6-capital-i/README.md`](versions/v6-capital-i/README.md).

![v6](versions/v6-capital-i/preview_v6.png)

> **Don't print v4 or either v5 for the 51 mm battery.** Above the battery those cases narrow to about 38 mm, so it fits its place but can't get into it. Their checks only looked at the battery in its final position. v3 also has some plastic over the battery and wasn't checked further. v6 fixes this with a separate battery cover.

Every older iteration stays in `versions/`, including the two v5 variants, both built from v4:
- `versions/v5-finger-bays-abs/` (commit `5307b9d`): ready-to-print G-code for the Creality CR-5 Pro H, with a purple ABS body and a black PLA or purple ABS lid. Uses steel or printed M3 screws.
- `versions/v5-reach-bays-printed-screws/` (on `main`, commit `03e532a`): PLA/PETG, no supports, printed P4.8 screws, "LAPUTA" on the back panel.

The two v5 variants are compared in `versions/v5-finger-bays-abs/README.md`. With the first, use steel M3 screws: its printed ones have no thread to grip.

## Versions (roll back with `git checkout <commit>`, or just use the folder)
| Version | Commit | Folder | What it is |
|---|---|---|---|
| v1-six-hole | `9289ca0` | `versions/v1-six-hole/` | 6 lid screws (4 PCB + 2 extra at USB-end corners) |
| v2-four-screw | `a8d051b` | `versions/v2-four-screw/` | 4 lid screws only, blind screw pockets, SD socket relief |
| v3-pcb-free-sd-access | `1424659` | `versions/v3-pcb-free-sd-access/` | PCB not screwed, M2 screws in corner towers, SD shelf + switch lever, SMAs at X=+-14. Superseded: card sat 7 mm inside the wall |
| v4-sd-bays-m3 | `b19adb5` | `versions/v4-sd-bays-m3/` | Side bays put SD, switch and 3 side holes at JCMK's original wall; v8-size M3 flat-head screws in corner columns; PCB on pegs, clamped by the lid; battery 3.3 mm toward USB-C; flat end faces |
| v5-reach-bays-printed-screws | `03e532a` (on `main`) | `versions/v5-reach-bays-printed-screws/` | v4 look, 3.8 mm deeper so the bay floors drop and a fingertip reaches the SD card and switch; no supports; printed P4.8x1.8 screws with threaded columns; LAPUTA on the back panel; CR-5 Pro G-code |
| v5-finger-bays-abs | `5307b9d` | `versions/v5-finger-bays-abs/` | Bays a fingertip can reach (SD and switch, no pen); 45° roofs at the SMA pockets; no wall under 0.4 mm; fillets, thicker rims; printed M3 screws; ABS/PLA G-code for the CR-5 Pro H with supports only under the bay floors |
| v6-capital-i | see the changelog | `versions/v6-capital-i/` | Capital I shape with truss ribs, all purple ABS, a separate battery cover so the battery can go in, printed 5.4 mm screws with matching threads, no supports, LAPUTA on the back, GPS and WIFI labels, screw-fit test plate |

## v6-capital-i at a glance (purple ABS, CR-5 Pro H)
- 62.0 x 76.9 x 24.75 mm, about 41 mm at the waist. Body, battery cover, lid and 6 screws: 31.0 g, 5 h 08 m
- JCMK 3000 mAh pack (51 x 51 x 10) with 0.75 mm free each side, 0.45 mm each end, 0.6 mm on top. It drops in from the top, under its own cover
- microSD card and power switch in a finger bay on the left; two SMA ports for GPS and WiFi antennas
- `sd-card/`: print `V6TUNE` first (filament test, about 1 h 45 m), then `V6TEST` (screw fit, 42 minutes), then `V6ALL`
- Checks: 76 of 77 pass with 1 warning; G-code 53/53. Stress model: at least 2 times a 4 kg push or a 1 N m twist. No good print yet: two test prints failed

## v5-finger-bays-abs at a glance (ABS, CR-5 Pro H)
See `versions/v5-finger-bays-abs/README.md` for:
- the print guide and how to send the files to the printer
- battery fit
- the ABS strength research with sources, and the orientation study

Checks: 62/64 pass with 2 warnings and 0 fails; G-code 33/33.
- 55.1 x 75.86 x 24.85 mm (3.7 mm taller than v4, which gives fingertip room in the bays)
- JCMK 3000 mAh pack (51 x 51 x 10) fits with 0.75 mm a side, 0.45 mm at each end and 0.5 mm on top
- `sd-card/`: `V5BODYA` (body, purple ABS, 24 g, 4 h 07 m), `V5LIDP` (lid + screws, black PLA, 10 g, 1 h 08 m), `V5LIDA` (lid + screws, purple ABS), `V5ALLA` (everything in purple ABS, 32 g, 5 h 17 m)
- Printed floor-down. 45° tilts were sliced and rejected: at most 0.8 g saved, the part stands on an edge, and layers end up across the case's main bending loads

## v5-reach-bays-printed-screws at a glance (PLA/PETG, no supports)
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

Scripts: `scripts/build8.py` (v6), `final_check_v6.py`, `slice_v6.py`, `gcode_check_v6.py`, `render_v6.py`; `scripts/build7.py` (v5-finger-bays-abs; builds from the v4 STLs), `screws_v5.py`, `final_check_v5.py`, `slice_v5.py`, `gcode_check_v5.py`, `render_v5.py`; `scripts/build6.py` (v5-reach-bays-printed-screws), `verify6.py`, `final_check6.py`, `slice6.py`, `render8.py`; `scripts/build5.py` (v4), `verify5.py`, `render6.py`, `render7.py` (+ `zr/zr.c`, a tiny z-buffer for the previews); `build4.py` (v3), `build3.py` (v2). The v2–v4 scripts need the original JCMK STLs in `orig/` (trimesh, manifold3d, shapely).
