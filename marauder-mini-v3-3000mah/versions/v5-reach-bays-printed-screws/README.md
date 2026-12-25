# v5: v4 look, fingertip-reachable bays, printed screws, LAPUTA back panel

Same look as v4: symmetric case, PCB and screen centred, side service bays on both sides, JCMK's screen window and joystick hole, 3.6 mm lid. Outer size **55.1 x 75.86 x 25.0 mm** (v4: 21.15 mm thick). The extra 3.8 mm of depth lets the bay floors drop so a fingertip reaches the microSD card and power switch.

![preview](preview_v5.png)

## v4 final-check failures and how v5 fixes them
| v4 failure | v5 change | v5 result |
|---|---|---|
| microSD and power switch: no fingertip pose reaches them in the 7.4 mm bay (0 of 100) | Battery sits 3.8 mm lower. Bay floor drops from Y 9.0 to Y 3.8 (5.6 mm below the card). Bays are longer: Z -20..27 (v4: -13..21.5) | SD: 6 poses with a fingernail (stock JCMK Mini: 7), 3 with bare flesh (stock: 4). Switch: 7 poses at each end of its travel. No tool needed |
| Two islands starting in mid-air at the SMA bores | The 0.2 mm slits left by v4's antenna-pocket fill are gone: solid SMA bosses, bore and recess have 45 deg teardrop roofs, the hex nut pocket ceiling is a 4.4 mm bridge | No islands |
| Lid: 0.23 mm sliver on the switch tab (stock chamfer tip) | Tab squared off, 0.93 x 1.2 mm | No wall under 0.4 mm |
| Bay floors needed supports | Floors run the full battery length and rest on the battery end walls, so the slicer prints them as 51 mm bridges. Corner blocks under the PCB towers now run full height | PrusaSlicer: 0 support needed, supports off in the G-code |
| (new) Printed screws | 4 printed screws, custom **P4.8 x 1.8** thread (90 deg, depth 0.7), modelled internal threads in the corner columns, countersunk 6.4 mm heads that sit 0.2 mm below the faceplate | Seated screws vs lid and columns: 0.0 mm3 interference. Thread engagement 10.6 mm |
| (new) LAPUTA | Thin monoline letters (0.8 mm stroke), 49.4 x 7.8 mm, debossed 0.6 mm across the top of the back panel (antenna end) | Reads correctly from behind with the antennas up. 0.9 mm of back panel left under the letters |

## Parts
- 4 printed screws from `MMv5_screws_*.gcode` (the plate prints 6, so you get 2 spares). **Metal M3 screws no longer fit.** The holes are threaded for the printed P4.8 x 1.8 screw.
- 2x SMA female bulkhead with u.FL/IPEX pigtail (WiFi + external GPS), 1/4-36 thread, 5/16 in nut, up to 7 mm of connector body behind the nut.
- JCMK 3000 mAh pack, 10 x 51 x 51 mm.

## Print (Creality CR-5 Pro, PrusaSlicer 2.7, `gcode-cr5pro/`)
| File | What | Settings | Time | Filament |
|---|---|---|---|---|
| `MMv5_case_PLA.gcode` / `_PETG` | body (back panel down) + lid (face down) on one plate | 0.2 mm, 3 walls, 25 % gyroid, **no supports**, bridges at 25 mm/s | 4 h 43 min | 10.8 m (26 cm3) |
| `MMv5_screws_PLA.gcode` / `_PETG` | 6 screws, head down | 0.12 mm, 3 walls, 100 % infill, 3 mm brim | 36 min | 0.55 m |

- PLA 210/60 C, PETG 235/75 C. Marlin 2 flavour, homes, uses a saved bed mesh if there is one (M420 S1), then draws a purge line.
- The two bay floors are 51 mm bridges over the battery. A little sag underneath is fine: it just rests on the pack.
- The LAPUTA letters are on the first layers. Keep the bed clean and level so they come out crisp.

## Assembly
1. Battery in, between the end walls, then plug it into the PCB.
2. PCB on the 4 pegs (they go in its own corner holes).
3. Fit the SMAs and connect the pigtails.
4. Put the lid on. Its SD and switch tabs drop into the bay notches.
5. Drive the 4 printed screws with a small flat or #1 Phillips driver. Snug them up, don't crank them.

## Checks
`scripts/verify6.py` gives 69/69 (`verify_v5.txt`). `scripts/final_check6.py` gives 30 pass, 3 warn, 0 fail (`final_check.txt`). The three warnings are informational:
- the two 51 mm bay-floor bridges
- JCMK's own 0.8 mm walls above the PCB ledge
- JCMK's stock USB-C opening, which is unchanged

Highlights:
- Parts are watertight, with one body each.
- Interference 0.0 mm3 for each of these:
  - lid vs body
  - PCB vs body and lid
  - battery vs body and lid, plus a 0.4 mm clearance shell all round the battery (0.3 mm under the bay floors)
  - SMA thread, nut and rear body vs everything
  - microSD swept from 30 mm outside the case to seated
  - switch envelope
  - pin paths
- The wall and lid inside the bays match JCMK's original, except the squared switch tab.
- The USB-C end wall, screen window and joystick zone match JCMK's original.
- Printed screws: the seated screws clear the lid and the threaded columns (0.0 mm3). Pushed 0.1 mm deeper, the head bears on the lid's seat cone. Offset half a pitch, the screw clashes, which proves the thread is really modelled. Column wall outside the thread is 1.25 mm, or 0.9 mm in the top 2 mm beside the PCB.
- Print orientation: no islands, no cantilevered overhangs, no walls under 0.4 mm. PrusaSlicer slices every part with 0 support.

## Not verified (no test print, no PCB model)
- Printed thread fit: 0.25 mm radial clearance per side. If a screw is tight, run it in and out once. PETG screws are tougher than PLA.
- PCB underside component height. There is now 8.3 mm between the battery top and the PCB (v4: 4.5 mm).
- SMA rear body length: up to 7 mm behind the nut is allowed.
