# v6 slicer files for the Creality CR-5 Pro H (PrusaSlicer 2.7)

The finished G-code is in `../sd-card/` (ABS) and `../sd-card-pla/` (PLA). This folder has what you need to slice it again.

| File | What it is |
|---|---|
| `cr5proh_base.ini` | Printer and print settings: 0.2 mm layers, 4 walls, 4 top and bottom layers, 15 % gyroid, **supports off** |
| `abs_purple.ini` | ABS: 245/240 °C, bed 100 °C, fan 0-25 %, 4 mm brim |
| `pla.ini` | PLA: 210/205 °C, bed 60 °C, fan 100 % from the second layer, 3 mm brim |
| `plates/*.3mf` | The 4 plates, already the right way up and scaled for shrink |
| `plates-pla/*.3mf` | The same 4 plates, scaled for PLA |
| `slice_report.json` | Filament and time for each plate, and the body sliced other ways |
| `slice_report_pla.json` | Filament and time for each PLA plate |
| `toolpaths.png` | Four layers of `V6ALL.gcode`, drawn from the file |
| `toolpaths-pla.png` | The same four layers of `PLA-ALL.gcode` |

**In PrusaSlicer:** `File > Import > Import Config...`, first `cr5proh_base.ini`, then `abs_purple.ini` for ABS or `pla.ini` for PLA. Open a plate, slice and export. Leave supports off: no part needs them.

**In Creality Print, Cura or Orca:** use `../print-ready-stl/` with the settings in the main README. Don't scale the parts again.

**Bed probing:** the start G-code runs `G29` on the hot bed. If your firmware keeps a saved mesh, change `G29` to `M420 S1` in `cr5proh_base.ini` and slice again.
