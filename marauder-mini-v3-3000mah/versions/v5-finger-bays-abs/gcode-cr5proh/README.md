# v5 slicer profiles for the Creality CR-5 Pro H (PrusaSlicer 2.7)

The finished G-code is in `../sd-card/` (copy it to the card). This folder holds everything needed to slice it again.

| File | What |
|---|---|
| `cr5proh_base.ini` | Printer and print settings. <ul><li>Printer: bed 5..295 x 5..220, max Z 380, 3 mm Bowden retraction, Marlin 2, relative E.</li><li>Print: 0.2 mm layers, 4 walls (Arachne), 5 top and 5 bottom layers, 15 % gyroid, organic supports.</li><li>Start G-code: bed heat → `G28` → `G29` → nozzle heat → purge.</li></ul> |
| `abs_purple.ini` | ABS: 245/240 °C, bed 100 °C, fan 0 % (bridges and short layers up to 25 %), 4 mm brim |
| `pla_black.ini` | PLA: 210/205 °C, bed 60 °C, fan 100 %, 3 mm brim |
| `supports_bay_floors_only.ini` | Supports only inside the enforcer volumes stored in the plates |
| `plates/*.3mf` | The 4 plates, already lying the right way and shrink-scaled. The body carries 2 support-enforcer boxes under its bay floors |
| `slice_report.json` | Filament, time, where the supports went; orientation study |
| `support_map.png` | The support paths read back from the G-code |

## Re-slice in PrusaSlicer (GUI)
1. **Load the profiles:** `File > Import > Import Config…`, three times, in this order:
   - `cr5proh_base.ini`
   - `abs_purple.ini` or `pla_black.ini`
   - `supports_bay_floors_only.ini`
2. **Open a plate:** for example `plates/V5BODYA.3mf`. The green enforcer boxes under the bay floors are part of it.
3. **Slice and export** the G-code.

The command line does the same: `python3 scripts/slice_v5.py` from `marauder-mini-v3-3000mah/`.

## Other slicers (Creality Print, Cura, Orca)
Use `../print-ready-stl/`. Those files are already lying the right way and pre-scaled: ABS x1.007 and PLA x1.003 in X/Y.
- Don't import the `.3mf` plates into these slicers: they would print the enforcer boxes as solid parts.
- Copy the settings above, and paint or block supports so they only go under the two bay floors:
  - left (SD) bay floor at 12.0 mm height
  - right bay floor at 15.7 mm height
