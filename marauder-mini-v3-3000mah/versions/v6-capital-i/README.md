# v6: a capital I in purple ABS, printed screws included

A new shape around the parts of v5: wide ends, a narrow waist, truss ribs on the sides and **LAPUTA** on the back. Everything prints in **purple ABS** on a **Creality CR-5 Pro H**, with no slicer supports. The four lid screws are printed too.

![preview](preview_v6.png)

| | |
|---|---|
| Size, lid on | 62.0 x 76.9 x 24.75 mm at the ends, about 41 mm wide at the waist |
| Printed parts | body, battery cover, lid, 4 screws (and 2 spares) |
| Plastic | **31.8 g** for everything, brim included |
| Print time (slicer estimate) | about **5 h 50 m** in ABS, one plate |
| Supports | none, on any part |

> **Don't print v4 or either v5 for this battery.** In all three, the case narrows to about 38 mm above the 51 mm battery, so the battery fits its place but can't get into it. The older checks only looked at the battery in its final position. v6 has a separate battery cover for this, and its check now lowers every part in, step by step.

> **Printing in PLA?** Use the `PLA-...` files and see [PLA version](#pla-version). The steps and settings just below are for ABS.

## Print it
1. Print **`V6TUNE`** first: about 1 h 45 m, 11 g. It tests the filament and the nozzle height, not the case. Read it with the [table below](#read-the-filament-test).
2. Then print **`V6TEST`**: about 45 minutes, 2.7 g. It is one threaded corner (printed twice), a piece of lid and one screw, all on one wide brim. Set the [Z-axis compensation](#what-to-set-on-the-printer) before you start.
3. Turn the screw into the corner by hand, through the piece of lid. It should go in smoothly, stop with its head level with the lid, and not pull out.
4. If it does, print **`V6ALL`**: body, battery cover, lid and 6 screws in one go (4 needed, 2 spare).

| File on the card | What it prints | ABS | Time |
|---|---|---|---|
| `V6TUNE.gcode` | **filament test, print this first** | 11 g | 1 h 45 m |
| `V6TEST.gcode` | screw-fit test | 2.7 g | 42 m |
| `V6ALL.gcode` | **everything** | 31.8 g | 5 h 50 m |
| `V6BODY.gcode` | body alone | 19.7 g | 3 h 37 m |
| `V6REST.gcode` | battery cover, lid and 6 screws | 12.3 g | 2 h 18 m |

### Read the filament test
`V6TUNE` prints two flat patches, three fins and an open box. The first layer takes about 20 minutes: the patches come first, so look at them while the brim prints.

| Look at | What you see | What to do |
|---|---|---|
| Patches `0` and `-1` (`-1` is printed 0.1 mm lower) | `0` is flat and its lines touch, `-1` is thin or rough | Height is right. Leave Z alone |
| | `0` has round lines with gaps, `-1` is flat | Press `Z-` once, during the brim |
| | both are round, loose lines | Stop. Set the height with paper again |
| | `0` scrapes the glass | Stop before `-1` starts, press `+Z` once, start again |
| | `0` is thin or rough, `-1` has almost no plastic | Press `+Z` once |
| Strings between the fins | fewest strings at one height | That is the cleanest temperature. From the foot up, 3.2 mm each: 245, 240, 235, 230, 225 °C |
| Snap the three fins | Hold the foot, push the narrow edge down on a kitchen scale, read the peak. **Wear glasses** | The height where it breaks is the weakest temperature. Every tested layer feels the same pull: 1 kg = 7 MPa |
| | all three snap under 1.5 kg | Temperature is not the cause. Dry the filament, and check the box wall |
| | they hold past 3 kg | Joints are good. Keep 235 °C |
| Box wall | 0.8 to 0.9 mm with a caliper | Right amount of plastic. Under 0.75 mm: too little comes out |
| Height of a fin | 28 mm | Much taller: the nozzle was raised during the print |

The lowest fin layers also get heat from the bed, so 245 °C has a small advantage. The 3 kg is a stress model's estimate for a typical ABS print (3.3 kg, with a range of 1.7 to 6.6), not a measurement.

**Why the first tests split.** From `scripts/abs_model.py`, estimates for a 7 mm column like the one that snapped:

| | Top as the next layer lands | Time a joint stays soft enough to weld |
|---|---|---|
| as printed, 12 s a layer | 112 °C: still soft, gets dragged | 240 s |
| as printed, fan on from layer 20 | 87 °C | 48 s |
| now, 30 s a layer, no fan | 81 °C: firm | 54 s |

Raising the nozzle by one press (0.1 mm) during a print leaves that joint about 14 % of its contact. Raising it by 3.5 mm that way spoils about 35 of 46 joints. **That is the main cause**, and no setting in the file can prevent it. In a [2021 study](https://www.torontomu.ca/content/dam/frames/publications/Foppiano_Saluja_Fayazbakhsh_2021.pdf) with clear ABS in a closed printer, joints were strongest at a 231 °C nozzle and weaker at 240 and above, so 235 stays the default until the fins say otherwise.

If the test screw is **too tight**, scale the screw to 98 % in Y and Z in your slicer. If it is **loose**, use 102 %. Leave X (its length) at 100 %, or the thread's pitch no longer matches. Then print the test again.

### Send it with the memory card
1. Download [`MMv6-sd-card.zip`](MMv6-sd-card.zip): open it on GitHub and click **Download raw file**.
2. Use the card that came with the printer, or any card up to 32 GB formatted as **FAT32**. In Windows, right-click the card's drive, choose **Format...**, pick **FAT32**, then **Start**. This erases the card, so copy anything you need off it first.
3. Unzip, and copy the four `.gcode` files to the **top level** of the card, not into a folder. Eject the card.
4. Put it in the printer, tap **Print**, and pick `V6TEST.gcode`.

### Or send it with a USB cable
1. Connect the PC to the printer and open Pronterface, Creality Print or another host program.
2. Pick the printer's COM port and connect. The speed is usually 115200 baud.
3. Load the `.gcode` file and start it. The PC must stay awake for the whole print, so the card is the better choice for the 5-hour one.

### What to set on the printer
Nothing by hand for temperature, speed or fan: the file sets them. On the printer:

| On the printer | Do this |
|---|---|
| Filament | load purple ABS with the nozzle at about 240 °C, until only purple comes out |
| Z-axis compensation (Adjust screen) | **Set it before the print, to the number you had after the paper test.** The files can't set it: it is stored in the printer, and an owner reports that it is kept from one print to the next. `+Z` moves the nozzle away from the bed, `Z-` moves it closer, 0.1 mm a press. If you don't know your number, come down with `Z-` one press at a time until paper drags lightly. Never jump to 0: that can drive the nozzle into the bed |
| While the brim prints | the brim is your gauge: its lines should be slightly flat and touch each other. Loose round strings: one press of `Z-`. Scraping: one press of `+Z` |
| Once the parts start | **leave Z alone.** Every press moves the nozzle for the rest of the print. If a part comes loose, stop the print instead |
| Print speed, flow | leave both at 100 % |
| Preheat (optional) | bed to 100 °C by hand (Control > Manual), nozzle off, door shut, 10 minutes. Then start the file. It warms the glass and the air in the case, and nothing looks frozen |
| Leveling | no need to run it first. The file probes the hot bed itself. Keep **Auto leveling on** (Setting > Leveling): with it off, the manual says the probed values are not used |
| Temperatures | don't change them, least of all while the bed heats: the printer waits for whatever bed number the screen shows, so 110 °C typed in by hand can make it wait forever or stop with "Heating Failed" |
| Door and top | closed from the moment the bed starts to heat |

### Settings already in the files
| Setting | Value |
|---|---|
| Nozzle | 235 °C, 0.4 mm |
| Bed | 100 °C under every line of plastic. It rests for a minute or two while the nozzle climbs, so the screen shows a target of 80 °C, then it goes back to 100 °C |
| Fan | off, 25 % on bridges only |
| Layers and walls | 0.2 mm, 4 walls (0.45 mm lines), 4 top and 4 bottom layers |
| Infill | 15 % gyroid. The body hardly uses any: its walls are solid |
| Brim | 8 mm, touching the parts and joining them all. Trim it off with a knife, also inside the lid's window and along the screws |
| Shortest layer | 30 s, so small parts can set before the next layer |
| Lift | the nozzle lifts 0.4 mm on every move between lines, so it clears a curled edge |
| Speed | first layer 10 mm/s, outer walls 30, inner walls 45, infill 60, travel 150 |
| Retraction | 3 mm at 45 mm/s |
| Supports | off. Leave them off |
| Shrink | parts are already 0.7 % larger in X and Y. Don't scale them again |

### ABS checklist
- [ ] Bed clean (isopropyl alcohol), thin layer of glue stick
- [ ] Enclosure closed before the bed heats
- [ ] Room ventilated: ABS gives off styrene fumes
- [ ] Filament dry. If it pops or strings, dry it for a few hours at about 80 °C
- [ ] After the print, leave the door shut for 20-30 minutes
- [ ] Measure the lid across its ends: **62.0 mm**. Under 61.7 mm, your ABS shrinks more than the files expect, so the board's pegs will be tight. Re-slice at a larger scale

## PLA version
The same parts and plates, sliced for PLA. The names on the printer's screen tell them apart: **`PLA-...` is PLA, `V6...` is ABS.** Don't print one with the other material.

| File | What it prints | PLA | Time | Same plate in ABS |
|---|---|---|---|---|
| `PLA-TEST.gcode` | screw-fit test, **print this first** | 1.8 g | 21 m | `V6TEST` |
| `PLA-ALL.gcode` | **everything** | 36.4 g | 5 h 03 m | `V6ALL` |
| `PLA-BODY.gcode` | body alone | 22.9 g | 3 h 17 m | `V6BODY` |
| `PLA-REST.gcode` | battery cover, lid and 6 screws | 13.6 g | 1 h 46 m | `V6REST` |

They are in [`MMv6-sd-card-PLA.zip`](MMv6-sd-card-PLA.zip) and `sd-card-pla/`.

- **Open the enclosure's door and top.** In a closed, warm box PLA can soften too early and jam the nozzle. This is the opposite of ABS.
- **Settings in the files:** nozzle 210 °C for the first layer, then 205 °C. Bed 60 °C. Fan off for the first layer, then 100 %. 3 mm brim. Layers, walls, infill and speeds are the same as for ABS, and supports are off.
- **Changing from ABS:** heat the nozzle to 240 °C, push PLA through until no ABS colour is left, then let it cool to 210 °C.
- **Shrink:** parts are already 0.3 % larger in X and Y. Don't scale them again. The battery, board pegs and printed screws fit at 0.2 to 0.4 % shrink. Print the body, cover, lid and screws all in the same material.
- **Heat:** PLA softens at about 55-60 °C. Don't leave a PLA case in a hot car or in strong sun. ABS is the better choice there.
- **Strength:** the figures under [Strong for its weight](#strong-for-its-weight) were worked out for ABS, not PLA. PLA is stiffer but more brittle, so go easy on the screws and avoid drops.

Checks: [`final_check_pla.txt`](final_check_pla.txt) 82 pass, 1 warning (the same thin lines in the lid as in ABS), 0 fail. [`gcode_check_pla.txt`](gcode_check_pla.txt) 57 pass, 0 fail, on the files as first sliced. `PLA-TEST` has failed once: see [First prints](#first-prints).

## First prints
| Date | File | Result |
|---|---|---|
| 2026-12-25 | `PLA-TEST` | Nothing came out of the nozzle. The printer's own record matched the file, so the fault was the filament feed or a blocked nozzle |
| 2026-12-26 | `V6TEST`, YXPOLYER ABS+ | Stringy and didn't stick, stopped on the first layer. The printer's record shows nozzle 245 °C and bed 105 °C, so the heat was as set. Most likely the nozzle was too high; not proven yet. The bed heat and first-layer speed were changed after this |
| 2026-12-26 | `V6TEST` again | Sat at about bed 110 °C and nozzle 150 °C and never started. The file had a 5 minute heat soak there, with nothing moving. The soak is out of all the ABS files |
| 2026-12-26 | `V6TEST`, no soak | Homed and probed the bed, then stopped with "Heating Failed". The printer's record shows the nozzle about to go from 150 to 245 °C, with the bed set to 110 °C. The bed was then set to 100 °C. The cause is not proven. The bed set to 110 °C adds load, but a healthy nozzle heater and power supply should cope with it, so check the hardware too: the red 115/230 V switch on the side (printer off and unplugged), then nozzle alone, bed alone, and **both together** from the screen. A weak power supply only shows with both on |
| 2026-12-26 | `V6TEST`, bed 100 °C | Failed during warm-up again. A photo shows the nozzle at 214 of 245 °C with the bed steady at 100 °C. The ABS files now heat the nozzle with the bed heater resting, to 235 °C instead of 245. That is a way round the weak spot, not a proven cure: if the nozzle still stops below 235 °C, look at its heater, sensor and wires |
| 2026-12-26 | `V6TEST`, nozzle 235, warm-up in steps | **Warm-up worked** and both heaters held (screen: 234 and 99 °C). Stringy, parts got knocked, and the threaded corner snapped off. Stopped at layer 47 of 55. The screen shows a Z-axis compensation of 4.0, and in the photos the parts are 3 to 4 mm too tall: the nozzle was raised during the print and laid its lines from too high. The files made it worse: small separate brims, 10 to 15 s a layer on the corner, and a loose 0.4 mm sliver beside it. Also, the fan came on at layer 20, about where the corner snapped. All four are fixed, see `scripts/grip_v6.py`. Not printed since |

## Put it together
You need: the printed parts, the Marauder Mini v3 board, the JCMK 3000 mAh battery (51 x 51 x 10 mm), two SMA pigtails with nuts, two antennas, a small flat screwdriver.

Everything goes in from the top, in this order. Run a finger round the battery room first and trim any sharp strings or blobs: the battery is a soft pouch.

1. **Antenna pigtails.** Put one in each port. The hexagon pocket inside holds the nut still. With the screen facing you and the antennas up, left is **GPS** and right is **WIFI**, as marked on the lid.
2. **Battery.** Lay it flat between the four low stops, wires toward the antennas, where there is room for them to come up. It should drop in with no force. Don't use a swollen battery.
3. **Battery cover.** Lower it over the battery: the wide shelf goes on the left. The six slots in its underside sit over the six low tongues on the body. Check that no wire is caught under it.
4. **Board.** First compare the plugs: the battery's red wire must meet the **+** mark on the board (see [Your battery](#your-battery)). Plug in the battery and pigtails, then lower the board onto its four pegs, over the cover.
5. **Lid.** It holds the cover and board down. Start all four screws by hand, then turn them **snug, not tight**. They are plastic: by hand calculation one twists off at roughly 0.14-0.20 N m, about a firm two-finger turn.
6. **Antennas.** Screw them on.

The **microSD card** and **power switch** sit in the finger bay on the left, under two notches in the lid. The three holes on the right take a paperclip for the board's side buttons.

## Which file is which
| You want to | Use |
|---|---|
| Print from the card in ABS | `MMv6-sd-card.zip`, or `sd-card/` |
| Print from the card in PLA | `MMv6-sd-card-PLA.zip`, or `sd-card-pla/` |
| Slice it yourself (Creality Print, Cura, Orca) | `print-ready-stl/` for ABS, `print-ready-stl-pla/` for PLA: right way up, already scaled for shrink. Supports **off** |
| Slice again in PrusaSlicer | `gcode-cr5proh/` |
| Edit the design | `cad/*.step` in any CAD program. `cad/*.part` and `main.asm` are the source, for Claude's 3D Builds designer |
| Use the plain shapes | `MarauderMiniv3-{Bottom,BatteryCover,Top}-3000mAh-v6.stl`, `MarauderMiniv3-Screw-P5.4x1.8x12-v6.stl` (not scaled) |

![plates](plate_v6.png)

## Does everything fit?
| Check | Result |
|---|---|
| Way in | pigtails, battery, cover, board and lid each go in along a straight path without touching |
| Battery 51 x 51 x 10 mm | no overlap. **0.75 mm** free each side, **0.45 mm** each end, **0.6 mm** on top |
| Battery with 0.4-1.0 % ABS shrink | 0.67-0.83 mm each side, 0.37-0.53 mm each end |
| Board | on four pegs in the body, held down by the lid |
| Two SMA ports, 28 mm apart | thread and nut fit, the nut can't turn |
| microSD card | slides in and out clear. A model fingertip reaches it in 6 of 100 positions |
| Power switch | reached in 7 to 9 of 200 positions |
| Screen | same 27 x 28 mm window as v1 to v5, now with rounded corners. A 25.5 x 26.5 mm picture still shows whole if it sits centred |
| Printed screws | 4.8 turns engaged, no clash when seated. Pulled without turning, the threads block |

### Your battery
The case is made for [JCMK's 3.7 V, 3000 mAh pack](https://justcallmekokollc.com/products/3-7v-lipo-battery): 10 x 51 x 51 mm, PH2.0 JST plug, 70 mm cable. Yours fits if it is no bigger than about 51.7 x 51.7 x 10.4 mm. Measure it first.

- **The seller says this pack is made for the Marauder v7, not for the Mini v3.** The listing gives no reason that we found. Size may be one: JCMK's own Mini v3 case is only 40.3 mm wide. This case solves the size, not the wiring.
- **Check the wiring before you plug it in.** The plug must match the socket on your board, and the red wire must meet the **+** mark. Packs are not all wired the same way round, and a reversed one can damage the board. Check with a multimeter if you have one.
- **Cable.** A typical PH2.0 plug (about 5.9 x 4.8 mm) passes up at the antenna end. In a straight line, 70 mm reaches a socket anywhere from the antenna end to the middle of the board, with 7 mm or more to spare. It may be too short if the socket is right at the USB-C end.

## Strong for its weight
The closed case was tested in a stress model with about 4 kg down on one end, 4 kg sideways, and a 1 N m twist. The target, set beforehand, was a factor of 2: twice the load before a typical print breaks or buckles. Body and lid hold together only through the four printed screws, as in the real case, so tighten all four. The battery cover, board and battery count for no help. Full figures: [`stress_test.txt`](stress_test.txt).

| Load | Lowest factor | Bends |
|---|---|---|
| Down on one end | **2.15** | 0.95 mm |
| Sideways | **3.16** | 0.30 mm |
| Twist | **2.14** | 0.48 mm |

These are estimates from a computer model, not a test of a real print. They leave out drops, heat and repeated bending. Have someone qualified check the design before you rely on it for more than an ordinary handheld case.

**What saves plastic**
- **Shape instead of supports.** The shoulders, brackets and port roofs lean at 45 degrees, so they carry themselves. The cover prints on its flat underside, so the finger bay's floor starts on the bed.
- **Ribs with a thin skin.** The sides are 0.95 mm skin with 1.8 mm ribs in a truss, like a row of small I-beams.
- **A narrow top.** Only the battery needs 51 mm. The board above it needs 38, so the case narrows there.
- **Walls, not infill.** Slicing the body with 3, 4 or 5 walls, or with 30 % infill, changes its weight by 0.1 g at most, because its walls are solid either way.

**What adds strength**
- 1.75 mm shoulders
- hips and waist that both flare out in a curve toward the antenna end, where the case bends most
- 45 degree slopes where the ends rise from the hips, in place of a square step
- rounded corners at the feet of the bay's rails and in the screen window (2.4 mm)
- screws printed lying down, so the layers run along them, with a smooth, full-width neck where they cross the lid

### Which way up to print the body
| Orientation | ABS | Supports | Time | On the bed |
|---|---|---|---|---|
| **Floor down (used)** | 19.5 g | none | 3 h 19 m | 4161 mm² |
| Upside down | 23.5 g | 3.7 g | 4 h 28 m | 433 mm² |
| Tilted 45° on its length | 23.6 g | 4.4 g | 4 h 56 m | 18 mm² |
| Tilted 45° on its width | 23.7 g | 4.5 g | 4 h 35 m | 75 mm² |
| Standing on a corner | 25.9 g | 6.9 g | 5 h 27 m | 1 mm² |

## Changes from v5
| Area | v5 | v6 |
|---|---|---|
| Battery | can't be put in | drops in from the top, under its own cover |
| Shape | rounded box | capital I with truss ribs |
| Lid screws | M3 x 12. The printed ones have no thread to grip | printed 5.4 mm screws, 1.8 mm pitch, with matching threads in the case. **Steel M3 screws don't fit** |
| Finger bays | both sides | left side only, where the card and switch are |
| Supports | slicer supports under two bay floors | none |
| Back | plain | LAPUTA |
| Lid | plain | GPS and WIFI labels, finger notches over the card and switch |

## Checks
- [`final_check.txt`](final_check.txt): 76 pass, 1 warning, 0 fail. It also moves every part in along its path, in order. The warning: 11 spots in the lid's first layers are one line wide, at the bevelled edge and around the lettering.
- [`gcode_check.txt`](gcode_check.txt): 53 pass, 0 fail. It reads the files back: bed limits, temperatures, layers, part count, and that no line is laid in mid-air. `gcode-cr5proh/toolpaths.png` shows four layers. This ran on the files as first sliced.
- [`gcode_retune_check.txt`](gcode_retune_check.txt): 108 pass, 0 fail. On 2026-12-26 the heat, the warm-up and the first-layer speed were changed in the sliced files (`scripts/retune_v6.py`). It compares every move with the original: same path, same plastic. Added moves: three 1 mm lifts while the nozzle heats. Then `scripts/grip_v6.py` changes the ABS files only: a wide brim, higher lifts, at least 30 s a layer, no fan except on bridges, and a second corner on `V6TEST`. Every other line of the parts is still exactly as sliced.
- [`gcode_tune_check.txt`](gcode_tune_check.txt): 16 pass, 0 fail. `scripts/tune_abs.py` writes `V6TUNE` without a slicer and compares every layer with the drawing.
- PrusaSlicer warns about "long bridging extrusions" on the body. That is the 7.7 mm lintel over the USB-C opening, an easy bridge.
## Not verified until you print it
- Nothing here has printed successfully yet: see [First prints](#first-prints). `V6TUNE` and `V6TEST` are the first real proof.
- How much *your* ABS shrinks, which is why you measure the lid.
- Part heights on the underside of the board. There is 8.2 mm between battery and board, and 5.2 mm over the cover's two cross bars.
- Where your battery's wires leave the pack. They need to face the antenna end.
- Where the battery socket sits on your board, its type, and which side is +.
- Thread length of your SMA pigtails.
- Your screen's picture size and position. 25.5 x 26.5 mm is typical for a 1.44 inch screen, not measured.
- Finger reach comes from a model fingertip (16 x 12 mm, with 1 mm of nail).

## Build it again
From `marauder-mini-v3-3000mah/`: `scripts/build8.py`, `final_check_v6.py`, `slice_v6.py --study`, `gcode_check_v6.py`, `render_v6.py`. For PLA, run `slice_v6.py`, `final_check_v6.py` and `gcode_check_v6.py` with `--pla`. Needs Python with numpy, trimesh, manifold3d, shapely, matplotlib and Pillow, plus PrusaSlicer 2.7 and gcc.

## Sources
Found by web search and read as search summaries only: the pages themselves could not be opened from the workspace, so check them before you quote them. v5's README lists more.
- Ribs and thin walls: [eFunda](https://www.efunda.com/designstandards/plastic_design/ribs.cfm), [Core77](https://www.core77.com/posts/66446), [Stratasys FDM guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf), [Machine Design](https://www.machinedesign.com/3d-printing/best-practices-fdm-3d-printing)
- Walls, infill and stiffness: [NSF public access paper](https://par.nsf.gov/servlets/purl/10087301), [Hackaday](https://hackaday.com/2024/02/25/one-object-to-print-but-so-many-settings/)
- Enclosure and ABS: [ETASR](https://etasr.com/index.php/ETASR/article/view/9762), [IJAMT](https://doi.org/10.1007/S00170-018-2969-7)
- ABS strength by print direction: [CORE](https://core.ac.uk/download/129148793.pdf), [IUPUI](https://scholarworks.iupui.edu/bitstream/1805/16102/1/Zhang_2017_tensile.pdf)
- Printing without supports: [Prusa](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135), [Tom's Hardware](https://www.tomshardware.com/how-to/3d-print-without-supports), [Snapmaker](https://www.snapmaker.com/blog/45-degree-rule-3d-printing/)
- Printer and ABS settings: [Top3DShop review](https://top3dshop.com/blog/creality-cr-5-pro-h-3d-printer-in-depth-review), [Siraya Tech](https://siraya.tech/blogs/news/creality-abs-filament-settings)
