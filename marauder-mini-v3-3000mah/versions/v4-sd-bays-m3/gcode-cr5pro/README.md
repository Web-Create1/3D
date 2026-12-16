# v4 G-code for the Creality CR-5 Pro

Sliced with PrusaSlicer 2.7.2 from `../MarauderMiniv3-*-3000mAh-v4.stl`. Both parts on one plate (`plate_v4.stl`):
body floor-down, lid outer-face-down.

| File | Material | Nozzle / bed | Time | Filament |
|---|---|---|---|---|
| MMv4_PLA.gcode | PLA | 210 first layer then 205 / 60 | ~5 h 04 m | 11.85 m, 28.5 cm3 (~35 g) |
| MMv4_PETG.gcode | PETG | 235 / 75 | ~5 h 04 m | 11.85 m, 28.5 cm3 (~36 g) |

Settings: 0.4 nozzle, 1.75 filament, 0.2 mm layers, 3 perimeters, 25% gyroid, Marlin 2 flavor,
relative E, 5 mm Bowden retraction, auto supports (bay floors, SMA nut pockets), 2-loop skirt.
Start G-code: G28, then `M420 S1` (turns on a saved mesh if your printer has one; harmless otherwise), purge line at X5.
Profiles: `cr5pro_base.ini` + `pla.ini` or `petg.ini`.

Known from `../final_check.txt`: the SD card and power switch sit 7.4 mm inside the side bays, so push the card
and slide the switch with a pen tip or plastic pick. A tiny wall tip on the lid switch tab (<0.4 mm) is dropped by the slicer.
