# Changelog
## v6-capital-i
- **Filament test added (2026-12-26):** `sd-card/V6TUNE.gcode`, written by `scripts/tune_abs.py`. Two patches for the nozzle height, three fins that snap at the weakest of five nozzle temperatures, and a box for the amount of plastic. `scripts/abs_model.py` estimates why the first ABS tests split
- **No cooling fan in the ABS files, except on bridges.** `V6TEST` turned it on from layer 20, about where its corner snapped. The PLA files now turn the fan off before the nozzle heats
- **PLA files added** next to the ABS ones, which are unchanged: `sd-card-pla/`, `MMv6-sd-card-PLA.zip`, `print-ready-stl-pla/` (X/Y x1.003), `gcode-cr5proh/pla.ini` and `plates-pla/`. Same design and plates. 36.4 g and 5 h 03 m for everything. Checks with `--pla`: `final_check_v6.py` 82 pass, 1 warning, 0 fail; `gcode_check_v6.py` 57/57
- **The battery now has a way in.** Above the 51 mm battery, v4 and both v5s narrow to about 38 mm, so it fits its place but can't get into it. **Don't print v4 or either v5 for the JCMK 3000 mAh battery.** In v6 everything over the battery is a separate cover that drops in after it, and the check moves every part in along its path
- New shape: a capital I. 62 mm wide at the two ends, about 41 mm at the waist, 56 mm round the battery. 62.0 x 76.86 x 24.75 mm with the lid on
- Truss ribs on the sides, ends and between the antennas (1.8 mm ribs, 0.95 mm skin). "LAPUTA" on the back, "GPS" and "WIFI" on the lid
- All purple ABS, screws included. New printed screw (5.4 mm, 1.8 mm pitch, 12 mm, smooth neck through the lid) with matching threads in the case. v5-finger-bays-abs's printed M3 screws had no thread to grip
- No supports on any part: 45 degree shoulders, brackets and port roofs, and the cover prints on its flat underside
- 31.0 g and 5 h 08 m for everything (v5: 32.2 g, 5 h 17 m)
- Stress model of the closed case, target 2: lowest factor 2.15 bend, 3.16 sideways, 2.14 twist. Estimates, see `stress_test.txt`
- One finger bay on the left for the microSD card and power switch, with finger notches in the lid
- V6TEST plate (22 minutes) proves the screw fit before the big print
- Designed in Partdown, the text format of Claude's 3D Builds designer (`cad/`), exported to STEP and STL
- Checks: `final_check_v6.py` 76 pass, 1 warning, 0 fail; `gcode_check_v6.py` 53/53
- Battery checked against the seller's listing (10 x 51 x 51 mm, PH2.0 plug, 70 mm cable): it fits, no design change. The README now says to check the plug's polarity, since the seller lists the pack for the Marauder v7 and not for the Mini v3, and lists what to set on the printer
## v5-finger-bays-abs
- Body 3.7 mm taller, with the battery at Y -7.2..2.8. The left bay floor is lowered to Y 3.3..4.5 and the bay runs Z -13..26. The lid now stops at JCMK's edge along the bay. Result: a bare fingertip seats the microSD (5 of 100 poses with 1 mm of nail) and slides the switch (5–8 of 200 poses); no pen needed
- SMA ports: v4's 0.28 mm slit is filled. Each bore, recess and hex nut pocket now has a 45° roof, so nothing starts printing in mid-air
- Lid: the SD and switch tabs are removed down to the PCB edge, so there is no wall under 0.4 mm
- Strength details: column-base fillets (r 4.8 → 3.6), floor-to-wall chamfers (0.35 mm along the pack, 0.75–1.5 mm elsewhere), 1 mm chamfers on the bay floors, side-wall top rims 0.8 → 1.35 mm, right rail 0.8 → 1.25 mm. One-line wall spots: 27 → 6
- New printable M3 x 12 flat-head screw (0.5 mm pitch), printed lying on a flat. Light duty; steel DIN 7991 is recommended
- CR-5 Pro H G-code: purple ABS body, black PLA or purple ABS lid, or all-ABS on one plate. ABS is pre-scaled +0.7 % in X/Y and PLA +0.3 %. Organic supports go only under the two bay floors, via enforcers (95 % of the support filament)
- Orientation study (flat vs 45° tilts vs upside down) and ABS research notes with sources in the v5 README
- Checks: `final_check_v5.py` 62 pass, 2 warnings, 0 fail; `gcode_check_v5.py` 33/33
## v5-reach-bays-printed-screws
- Fixes all 5 v4 final-check failures, keeps the v4 look
- Case 3.8 mm deeper (25.0 mm), battery lower (Y -7.3..2.7); bay floors from Y 9.0 to 3.8, bays Z -20..27: fingertip reaches the microSD (6 poses, stock 7) and switch (7 + 7)
- Bay floors span between the battery end walls (51 mm bridges); corner blocks full height; PrusaSlicer needs 0 support
- Solid SMA bosses (no slits, no islands), teardrop bore and recess roofs
- Lid switch tab squared off (0.93 x 1.2 mm), no wall under 0.4 mm
- Printed screws: P4.8 x 1.8 90 deg thread, 14 mm, 6.4 mm countersunk head 0.2 below the face; modelled internal threads in the columns at (+-22.9, +-33.3), r3.9
- "LAPUTA" debossed 0.6 mm across the top of the back panel, reads from behind with the antennas up
- CR-5 Pro G-code: case plate (PLA/PETG) and 6-screw plate (PLA/PETG)
- Verified 69/69 (scripts/verify6.py); final check 30 pass / 3 warn / 0 fail (scripts/final_check6.py)
## v4-sd-bays-m3
- Side service bays (Z -13..21.5, both sides): wall + lid inside them are JCMK's original, so microSD, power switch and the 3 right-side holes work like stock with the PCB centred
- Screws: 4x M3 flat head (Marauder v8 spec: 3.3 clearance, 90 deg countersink to 6.3, 3.0 thread-forming hole) in corner columns at (+-22.9, +-33.0); v3 M2 towers removed
- PCB: 4 printed 1.9 mm locating pegs in its own corner holes, JCMK side ledges in the bays, clamped by the lid
- Battery moved 3.3 mm toward USB-C (Z -22.2..28.8) for SMA pigtail room; floor ribs moved with it
- Removed v3 SD shelf, switch lever and +X pin block
- End faces made flat to the corners (0.6 mm stretch band removed), plan corners R2.5
- Verified 60/60 (scripts/verify5.py)
## v3-pcb-free-sd-access
- Lid screws moved off the PCB into 4 corner towers at (+-23.05, +-34.4); old PCB-hole screws filled
- PCB located by tower faces and end walls, clamped by the lid
- Added SD card shelf, switch shelf plus printable lever, guide block for the 3 pin holes on the +X wall
- SMA ports moved inward from X=+-22.3 to X=+-14.0
- Verified: watertight, interference 0.0 mm3 for lid, battery, SMA nuts, card sweep, lever sweep, pin sweep
## v2-four-screw
- Removed the 2 extra lid screw holes and the 2 extra body pilots (6 -> 4 screws)
- Kept blind 1.7 mm screw pockets at the 4 PCB posts (verified blind, solid underneath)
- Added SD socket relief pocket under a 1.2 mm skin
- Verified: watertight, one body each, lid/body interference 0.0 mm3, joystick hole and pocket identical to original, battery box interference 0.0 mm3
## v1-six-hole
- First 3000 mAh version: 55.1 mm wide, 6 screws
