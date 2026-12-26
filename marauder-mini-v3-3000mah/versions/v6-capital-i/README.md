# v6: a capital I in purple ABS, printed screws included

A new shape around the parts of v5: wide ends, a narrow waist, truss ribs on the sides and **LAPUTA** on the back. Everything prints in **purple ABS** on a **Creality CR-5 Pro H**, with no slicer supports. The four lid screws are printed too.

![preview](preview_v6.png)

| | v6 | v5-finger-bays-abs |
|---|---|---|
| Size, lid on | 62.0 x 76.9 x 24.75 mm at the ends, about 41 mm wide at the waist | 55.1 x 75.9 x 24.85 mm |
| Plastic for everything, 6 screws included | **29.9 g** | 32.2 g |
| Print time (slicer estimate) | **4 h 54 m** | 5 h 17 m |
| Supports | 0.16 g of snap-off fins | 4.4 g |
| Printed screws | hold: matching threads in the case | nothing to grip, use steel M3 with v5 |
| Stress test, lowest factor (bend / sideways / twist) | **2.61 / 3.29 / 2.59** | 1.67 at most / 1.72 / 2.03 |

> **If you still print v5:** its printed M3 screws are 2.9 mm thick in 3.0 mm holes, so they have no thread to hold. Use steel M3 x 12 flat-head screws with v5.

## Print it
1. Print **`V6TEST`** first: 22 minutes, 1.6 g. It is one threaded corner, a piece of lid and one screw.
2. Turn the screw into the corner by hand, through the piece of lid. It should go in smoothly, stop with its head level with the lid, and not pull out.
3. If it does, print **`V6ALL`**: body, lid and 6 screws in one go (4 needed, 2 spare).

| File on the card | What it prints | ABS | Time |
|---|---|---|---|
| `V6TEST.gcode` | screw-fit test | 1.6 g | 22 m |
| `V6ALL.gcode` | **everything** | 29.9 g | 4 h 54 m |
| `V6BODY.gcode` | body alone | 21.4 g | 3 h 37 m |
| `V6LID.gcode` | lid and 6 screws | 8.6 g | 1 h 18 m |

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

### Settings already in the files
| Setting | Value |
|---|---|
| Nozzle | 245 °C first layer, then 240 °C, 0.4 mm |
| Bed | 100 °C |
| Fan | off, up to 25 % on bridges and very short layers |
| Layers and walls | 0.2 mm, 4 walls (0.45 mm lines), 4 top and 4 bottom layers |
| Infill | 15 % gyroid. The body has no room for any: its walls are solid |
| Brim | 4 mm |
| Supports | off |
| Shrink | parts are already 0.7 % larger in X and Y. Don't scale them again |

### ABS checklist
- [ ] Bed clean (isopropyl alcohol), thin layer of glue stick
- [ ] Enclosure closed before the bed heats
- [ ] Room ventilated: ABS gives off styrene fumes
- [ ] Filament dry. If it pops or strings, dry it for a few hours at about 80 °C
- [ ] After the print, leave the door shut for 20-30 minutes
- [ ] Measure the lid across its ends: **62.0 mm**. Under 61.7 mm, your ABS shrinks more than the files expect, so the board's pegs will be tight. Re-slice at a larger scale

## Put it together
You need: the printed parts, the Marauder Mini v3 board, the JCMK 3000 mAh battery (51 x 51 x 10 mm), two SMA pigtails with nuts, two antennas, a small flat screwdriver.

1. **Snap out the 7 fins** under the finger bay (left side, inside the body). Push each one sideways with pliers. **Then run a finger along that wall and cut or sand off every stub.** The battery is a soft pouch that sits 0.75 mm from it, and a sharp stub could pierce it.
2. **Antenna pigtails.** Put one in each port. The hexagon pocket inside holds the nut still. With the screen facing you and the antennas up, left is **GPS** and right is **WIFI**, as marked on the lid.
3. **Battery.** Lay it flat between the four low stops. It should drop in with no force. Don't use a swollen battery.
4. **Board.** Plug in the battery and pigtails, then lower the board onto its four pegs.
5. **Lid.** Put it on, start all four screws by hand, then turn them **snug, not tight**. They are plastic: by hand calculation one twists off at roughly 0.14-0.20 N m, about a firm two-finger turn.
6. **Antennas.** Screw them on.

The **microSD card** and **power switch** sit in the finger bay on the left, under two notches in the lid. The three holes on the right take a paperclip for the board's side buttons.

## Which file is which
| You want to | Use |
|---|---|
| Print from the card | `MMv6-sd-card.zip`, or `sd-card/` |
| Slice it yourself (Creality Print, Cura, Orca) | `print-ready-stl/`: right way up, already scaled for shrink, fins included. Supports **off** |
| Slice again in PrusaSlicer | `gcode-cr5proh/` |
| Edit the design | `cad/*.step` in any CAD program. `cad/*.part` and `main.asm` are the source, for Claude's 3D Builds designer |
| Use the plain shapes | `MarauderMiniv3-{Bottom,Top}-3000mAh-v6.stl`, `MarauderMiniv3-Screw-P5.4x1.8x12-v6.stl` (not scaled, no fins) |

![plates](plate_v6.png)

## Does everything fit?
| Check | Result |
|---|---|
| Battery 51 x 51 x 10 mm | no overlap. **0.75 mm** free each side, **0.45 mm** each end, **0.6 mm** on top |
| Battery with 0.4-1.0 % ABS shrink | 0.67-0.83 mm each side, 0.37-0.53 mm each end |
| Board | on four pegs, held down by the lid |
| Two SMA ports, 28 mm apart | thread and nut fit, the nut can't turn |
| microSD card | slides in and out clear. A model fingertip reaches it in 9 of 100 positions (v5: 5) |
| Power switch | reached in 9-11 of 200 positions (v5: 5-8) |
| Printed screws | 4.8 turns engaged, no clash when seated. Pulled without turning, the threads block |

Your battery fits if it is no bigger than about 51.7 x 51.7 x 10.4 mm. Measure it first.

## Strong for its weight
The closed case was stress tested next to v5 with the same loads: about 4 kg down on one end, 4 kg sideways, and a 1 N m twist. The target, set beforehand, was a factor of 2: twice the load before a typical print breaks or buckles. Full figures: [`stress_test.txt`](stress_test.txt).

| Load | v6 factor | v5 factor | v6 bends | v5 bends |
|---|---|---|---|---|
| Down on one end | **2.61** | 1.67 at most | 0.67 mm | 0.75 mm |
| Sideways | **3.29** | 1.72 | 0.26 mm | 0.27 mm |
| Twist | **2.59** | 2.03 | 0.37 mm | 0.42 mm |

These are estimates from a computer model, not a test of a real print. They leave out drops, heat and repeated bending. Have someone qualified check the design before you rely on it for more than an ordinary handheld case.

The tests showed that a narrow waist bends most at the corner where it meets the antenna end, so that is where the plastic went.

**What saves plastic**
- **Shape instead of supports.** The shoulders over the battery, the brackets and the port roofs all lean at 45 degrees, so they carry themselves. Seven thin fins (0.16 g) hold up the one flat ceiling.
- **Ribs with a thin skin.** The sides are 0.95 mm skin with 1.8 mm ribs in a truss, like a row of small I-beams.
- **A narrow top.** Only the battery needs 51 mm. The board above it needs 38, so the case narrows there.
- **Walls, not infill.** Slicing the body with 3, 4 or 5 walls, or with 30 % infill, changes the weight by 0.2 g at most, because its walls are solid either way.

**What adds strength**
- 1.75 mm shoulders
- a curved bracket and a filled inner corner at the antenna end
- rounded corners at the feet of the bay's rails and in the screen window
- screws printed lying down, so the layers run along them

### Which way up to print the body
| Orientation | ABS | Supports | Time | On the bed |
|---|---|---|---|---|
| **Floor down, own fins (used)** | **21.4 g** | none | **3 h 37 m** | 4144 mm² |
| Floor down, slicer supports | 22.4 g | 1.1 g | 3 h 57 m | 4144 mm² |
| Tilted 45° on its length | 25.2 g | 4.4 g | 5 h 07 m | 17 mm² |
| Tilted 45° on its width | 25.9 g | 5.0 g | 5 h 06 m | 75 mm² |
| Standing on a corner | 28.3 g | 7.6 g | 5 h 50 m | 1 mm² |
| Upside down | 25.1 g | 3.4 g | 4 h 40 m | 566 mm² |

## Changes from v5
| Area | v5 | v6 |
|---|---|---|
| Shape | rounded box | capital I with truss ribs |
| Lid screws | M3 x 12 | printed 5.4 mm screws, 1.8 mm pitch, with matching threads in the case. **Steel M3 screws don't fit** |
| Finger bays | both sides | left side only, where the card and switch are |
| Supports | slicer supports under two bay floors | 7 fins that are part of the body |
| Back | plain | LAPUTA |
| Lid | plain | GPS and WIFI labels, finger notches over the card and switch |

## Checks
- [`final_check.txt`](final_check.txt): 64 pass, 1 warning, 0 fail. The warning: 11 spots in the lid's first layers are one line wide, at the bevelled edge and around the lettering.
- [`gcode_check.txt`](gcode_check.txt): 53 pass, 0 fail. It reads the files back: bed limits, temperatures, layers, part count, and that no line is laid in mid-air. `gcode-cr5proh/toolpaths.png` shows four layers.
- PrusaSlicer still warns about "floating bridge anchors" on the body. That is the bay floor resting on the fins, and the check above followed those lines: the longest straight stretch with nothing under it anywhere is 8 mm.

## Not verified until you print it
- Nothing here has been printed yet. `V6TEST` is the first real proof.
- How much *your* ABS shrinks, which is why you measure the lid.
- Part heights on the underside of the board. There is 8.2 mm between battery and board.
- Thread length of your SMA pigtails.
- Finger reach comes from a model fingertip (16 x 12 mm, with 1 mm of nail).

## Build it again
From `marauder-mini-v3-3000mah/`: `scripts/build8.py`, `final_check_v6.py`, `slice_v6.py --study`, `gcode_check_v6.py`, `render_v6.py`. Needs Python with numpy, trimesh, manifold3d, shapely, matplotlib and Pillow, plus PrusaSlicer 2.7 and gcc.

## Sources
Found by web search and read as search summaries only: the pages themselves could not be opened from the workspace, so check them before you quote them. v5's README lists more.
- Ribs and thin walls: [eFunda](https://www.efunda.com/designstandards/plastic_design/ribs.cfm), [Core77](https://www.core77.com/posts/66446), [Stratasys FDM guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf), [Machine Design](https://www.machinedesign.com/3d-printing/best-practices-fdm-3d-printing)
- Walls, infill and stiffness: [NSF public access paper](https://par.nsf.gov/servlets/purl/10087301), [Hackaday](https://hackaday.com/2024/02/25/one-object-to-print-but-so-many-settings/)
- Enclosure and ABS: [ETASR](https://etasr.com/index.php/ETASR/article/view/9762), [IJAMT](https://doi.org/10.1007/S00170-018-2969-7)
- ABS strength by print direction: [CORE](https://core.ac.uk/download/129148793.pdf), [IUPUI](https://scholarworks.iupui.edu/bitstream/1805/16102/1/Zhang_2017_tensile.pdf)
- Printing without supports: [Prusa](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135), [Tom's Hardware](https://www.tomshardware.com/how-to/3d-print-without-supports), [Snapmaker](https://www.snapmaker.com/blog/45-degree-rule-3d-printing/)
- Printer and ABS settings: [Top3DShop review](https://top3dshop.com/blog/creality-cr-5-pro-h-3d-printer-in-depth-review), [Siraya Tech](https://siraya.tech/blogs/news/creality-abs-filament-settings)
