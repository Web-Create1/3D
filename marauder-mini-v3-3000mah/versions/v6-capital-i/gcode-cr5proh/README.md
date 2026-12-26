# v6 slicer files for the Creality CR-5 Pro H (PrusaSlicer 2.7)

The finished G-code is in `../sd-card/` (ABS) and `../sd-card-pla/` (PLA). This folder has what you need to slice it again.

| File | What it is |
|---|---|
| `cr5proh_base.ini` | Printer and print settings: 0.2 mm layers, 4 walls, 4 top and bottom layers, 15 % gyroid, **supports off** |
| `abs_purple.ini` | ABS: 235 °C, bed 100 °C, first layer 10 mm/s, fan off except 25 % on bridges, 8 mm brim touching the parts, at least 30 s a layer |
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

## File and card rules for the CR-5 Pro H

| | Printer limit | Used here |
|---|---|---|
| Print area | 300 x 225 x 380 mm | 5-295 x 5-220 mm |
| Nozzle | 0.4 mm, 300 °C max | PLA 210/205 °C, ABS 235 °C |
| Bed | 110 °C max | PLA 60 °C, ABS 100 °C |
| Layers | 0.1-0.3 mm | 0.2 mm |
| Print speed | up to 60 mm/s | 20-60 mm/s, ABS first layer 10 |

- **PLA:** open the enclosure's door and top. **ABS:** keep them closed.
- **Card:** first partition FAT32, 32 GB or smaller. A larger card can work if it has a FAT32 partition of that size.
- **Files:** in the top folder, not a subfolder. Keep the `.gcode` ending and use short names with only letters and numbers, such as `PLATEST.gcode`.
- **Screen says "card removed" or lists nothing:** check the contact before the files. With a microSD adapter, set its tab to unlocked and push the card all the way in. Turn the printer on, insert the card, wait 5 seconds, then open the print menu. If that fails, try another adapter or a full-size SD card.
