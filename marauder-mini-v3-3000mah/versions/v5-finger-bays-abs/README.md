# v5: finger-reachable bays, ABS-ready, sliced for the Creality CR-5 Pro H

Built from v4 with `scripts/build7.py`. Outer size **55.1 x 75.86 x 24.85 mm**. That is 3.7 mm taller than v4, and the extra height buys fingertip room in the side bays. Body in **purple ABS**; lid in **black PLA** or purple ABS.

![preview](preview_v5.png)

## Two v5 variants: which one to print
`main` also has `versions/v5-reach-bays-printed-screws/`, made in a separate run on 16 Dec 2026. Both variants fix v4's problems, but they take different routes:

| | **v5-finger-bays-abs (this folder)** | v5-reach-bays-printed-screws |
|---|---|---|
| Material / printer | **purple ABS + black PLA, CR-5 Pro H profile**, shrink-compensated | PLA / PETG, CR-5 Pro profile |
| Bay floors | 1.2 mm floors on organic supports (4.1 g) | 51 mm bridges between the battery end walls, no supports |
| Screws | **steel M3 x 12 flat head** (DIN 7991) in 3.0 mm holes, or printed M3 x 12 | printed P4.8 x 1.8 screws in threaded columns only; steel M3 no longer fits |
| Back panel | plain | "LAPUTA" debossed |
| Size | 55.1 x 75.86 x 24.85 mm | 55.1 x 75.86 x 25.0 mm |

**For a purple ABS build, use this folder.**
- ABS prints with little or no part-cooling fan, so a 51 mm bridge sags more than it does in PLA. Supported floors are the safe choice.
- Steel screws in thread-forming holes hold much better than printed threads.

For PLA or PETG with no supports and the LAPUTA lettering, use the other folder.

## Files: what to use
| You want to... | Use |
|---|---|
| Print on the CR-5 Pro H from its SD card | `sd-card/*.gcode`, or the same 4 files in `MMv5-sd-card.zip` |
| Slice yourself in Creality Print, Cura or Orca | `print-ready-stl/`: already lying the right way and pre-scaled for shrink |
| Re-slice in PrusaSlicer with the same supports | `gcode-cr5proh/plates/*.3mf` + `gcode-cr5proh/*.ini` (see that folder's README) |
| Edit the design | `MarauderMiniv3-{Bottom,Top}-3000mAh-v5.stl`, `MarauderMiniv3-Screw-M3x12-printable-v5.stl` (design orientation, not scaled) |

## G-code for the CR-5 Pro H (all checked: `gcode_check.txt`, 33/33 pass)
| SD file | Plate | Material | Filament | Time (estimate) | Supports |
|---|---|---|---|---|---|
| `V5BODYA.gcode` | body | **purple ABS** | 23.95 g (9.57 m) | 4 h 07 m | 4.14 g, only under the 2 bay floors |
| `V5LIDP.gcode` | lid + 6 printed screws | **black PLA** | 9.72 g (3.26 m) | 1 h 08 m | none |
| `V5LIDA.gcode` | lid + 6 printed screws | purple ABS | 8.31 g (3.32 m) | 1 h 10 m | none |
| `V5ALLA.gcode` | body + lid + 6 screws, one print | purple ABS | 32.17 g (12.86 m) | 5 h 17 m | 4.44 g, only under the 2 bay floors |

**Two-colour build:** `V5BODYA` (purple ABS) + `V5LIDP` (black PLA). **All-purple first print:** `V5ALLA` alone.

Settings: 0.4 nozzle, 0.2 mm layers, 4 walls (Arachne), 5 top and 5 bottom layers, 15 % gyroid, organic supports. Bed 5..295 x 5..220, 3 mm Bowden retraction.
- **ABS:** 245 °C first layer, then 240 °C. Bed 100 °C. Fan 0 %, up to 25 % only on bridges and fast layers. 4 mm brim.
- **PLA:** 210/205 °C. Bed 60 °C. Fan 100 %. 3 mm brim.

**Shrink compensation:** ABS parts are pre-scaled +0.7 % in X/Y, PLA parts +0.3 %. Height is not scaled. Mixed ABS + PLA parts still line up for any ABS shrink from 0.4 to 1.0 % (`final_check.txt` section 3).

**Start G-code:** heat the bed, `G28` (home), `G29` (probe the hot bed), heat the nozzle, purge line at X5. If your firmware keeps a saved mesh instead, change `G29` to `M420 S1` in `gcode-cr5proh/cr5proh_base.ini` and re-slice.

## How to send it to the printer (SD card)
1. **Download.** On GitHub, open `marauder-mini-v3-3000mah/versions/v5-finger-bays-abs/MMv5-sd-card.zip` on this branch and click **Download raw file**.
2. **Format the card as FAT32.** Use the card that came with the printer, or any card up to 32 GB. In Windows File Explorer, right-click the card's drive (for example D:), choose **Format…**, set **File system: FAT32**, and click **Start**. This erases the card. Windows only offers FAT32 up to 32 GB, so for a bigger card use a smaller one.
3. **Copy the files.** Unzip, then copy the four `.gcode` files to the **top level** of the card, not into a folder. Eject the card safely.
4. **Print.** Put the card in the CR-5 Pro H. On the touchscreen, tap **Print** and pick `V5BODYA.gcode` (or `V5ALLA.gcode`). The printer heats the bed, homes, probes the bed, heats the nozzle, draws a purge line and starts.

**Other ways to send:**
- **USB cable** from a PC running Creality Print, Pronterface or another host. The PC must stay awake for the whole 4–5 h print.
- **Creality Wi-Fi Box** with the Creality Cloud app.
- **OctoPrint** on a Raspberry Pi connected over USB.

The SD card is the most reliable for long ABS prints.

## Print checklist (ABS)
- **Bed.** Clean the bed with isopropyl alcohol. A thin layer of glue stick helps ABS stick.
- **Enclosure.** Close the door and lid of the enclosure before you start. Let the part cool inside for 20–30 min after the print ends; opening early or drafts cause warping and layer cracks.
- **Fumes.** ABS gives off styrene fumes. Ventilate the room, not the enclosure.
- **PLA after ABS.** Open the enclosure door or top for PLA, otherwise heat creep can jam the hotend.
- **Least waste: print a lid first.** `V5LIDA` takes 1 h 10 m and 8 g, and tests adhesion and shrink. Measure it: it should be **55.10 mm** wide. Under 54.85 mm means your ABS shrinks more than about 1.2 %; re-slice at 1.010 before you spend 24 g on the body.
- **After printing:**
  - Snap the organic supports out from under the two bay floors. Reach in from the open top with pliers. Clear the nubs off the underside, because the pack has 0.5 mm of headroom there.
  - If a steel M3 screw is very tight, run a 3.0 mm drill through its hole once.

## Assembly
1. **Battery.** Put the battery in between the floor ribs and plug it into the PCB.
2. **PCB.** Drop it onto the 4 pegs.
3. **SMA connectors.** Fit both bulkheads at X ±14: the hex pockets stop the nuts turning. Connect the pigtails.
4. **Lid.** Put the lid on and drive 4 screws.
   - **Use steel M3 x 12 flat head, DIN 7991 (hex) or ISO 7046 (Phillips).** Both sit flush. ISO 10642 heads (up to 6.72 mm wide) stand 0.21 mm proud.
   - The printed M3 x 12 screws are light duty: thread them in by hand and don't over-tighten.
5. **SD card and power switch.** Bare fingers work, no pen or pick needed. In the model, a fingertip with 1 mm of nail seats the SD card from 60–80° above the bay. The switch slides with a fingernail.

## Battery fit: JCMK 3000 mAh, 51 x 51 x 10 mm (confirmed again for v5)
| Check | Result |
|---|---|
| Pack vs body and lid | 0.0 mm³ interference |
| Cavity width | 52.5 mm → **0.75 mm a side** |
| Length between the floor ribs | **0.45 mm at each end** |
| Headroom under the bay floors | **0.5 mm** (floor top Y -7.2, bay-floor underside Y 3.3) |
| 0.4 mm clearance shell all round the pack | touches nothing |
| With ABS shrink of 0.4–1.0 % (compensated) | side gap 0.67–0.83 mm, end gap 0.37–0.53 mm |

Measure your own pack before printing. It fits if it is no bigger than about **51.7 x 51.7 x 10.4 mm**; the binding size is the length between the ribs. A swollen ("puffy") LiPo is a replacement, not a fit problem.

## What changed from v4
| Area | v4 | v5 |
|---|---|---|
| SD and switch reach | 7.4 mm deep bay, needed a pen or pick | Bay floor lowered and lengthened (Z -13..26), lid stops at JCMK's edge along the bay. Fingertip reaches both (model: 5 SD poses, 5–8 switch poses) |
| Height | 21.15 mm | 24.85 mm (+3.7 mm), battery Y -7.2..2.8 |
| SMA nut pockets | 2 spots started printing in mid-air; 0.28 mm slit | Each hole and the hex pocket get a 45° roof (no mid-air starts); slit filled |
| Lid switch tab | wall under 0.4 mm (dropped by the slicer) | Tab removed down to the PCB edge; no wall under 0.4 mm anywhere |
| Strength details | sharp inside corners | <ul><li>column-base fillets (r 4.8 → 3.6)</li><li>floor-to-wall chamfers (0.35 mm along the pack, 0.75–1.5 mm elsewhere)</li><li>1 mm chamfers on the bay floors</li><li>side-wall top rims 0.8 → 1.35 mm</li><li>right rail 0.8 → 1.25 mm</li></ul> |
| Thin (one-line) wall spots | 27 | 6 (left as JCMK designed them at the USB-C end) |
| Supports | auto: bay floors + SMA pockets | Organic, only under the 2 bay floors (95 % of the support filament; the rest are branch roots). |
| Printed screws | none | M3 x 12 flat head, 0.5 mm pitch, printed lying on a flat |

## Strength per gram: what the research says and what was applied
1. **Layers are the weak direction.** FDM ABS pulled *across* its layers comes out roughly 30–50 % weaker than along them. A Griffith University study found about 30 % lower stiffness and >50 % lower strength; an ITEGAM-JETIA study found 44 %. A UT Austin study found little difference, the outlier.
   - **Applied:** keep the case's main loads in the layer plane. See the orientation study below.
2. **Walls matter more than infill.** Extra perimeters add more strength per gram than more infill; 3–5 walls with 20–30 % infill is the usual advice for enclosures.
   - **Applied:** 4 walls at 0.45 mm. That makes every 1.2–1.8 mm wall fully solid, so the body slices to about 91 % solid anyway. Infill (15 % gyroid) only fills the thick spots: screw columns, rims and fillets. Raising infill would add mass, not strength.
3. **Round the corners.** Sharp inside corners concentrate stress; fillets and chamfers spread it.
   - **Applied:** the fillets and chamfers in the table above, including the floor-to-wall and column bases where a drop loads the case.
4. **Diagonal (45°) printing.** Slant 3D's 45° method spreads the weak direction across all faces and can cut supports. It needs a part designed for it, with chamfered edges and built-in support fins, and it leaves diagonal layer lines on every face.
   - **Tested on this body:** see the orientation study below.
5. **ABS needs heat and no drafts.** Typical settings are nozzle 240–255 °C, bed 100–110 °C, little or no fan, a closed enclosure and a brim.
   - **Applied:** 245/240 °C, bed 100 °C (the CR-5 Pro H maximum), fan 0–25 %, 4 mm brim. ABS shrinks about 0.7–1.6 %, so the parts are pre-scaled in X/Y.
6. **Supports.** Organic (tree) supports use less filament and touch the part only where needed. Enforcers or painted supports stop them going anywhere else.
   - **Applied:** support enforcers under the two bay floors only (the 3MF plates), 0.2 mm top gap, 2 interface layers, no supports on bridges. That is 4.14 g against 4.60 g with auto supports, and none on the outside faces, the SMA holes or the screw columns.
7. **Printed threads.** M3 (0.5 mm pitch) prints on a 0.4 mm nozzle but is light duty.
   - **Applied:** steel screws in thread-forming 3.0 mm holes with 2.1 mm of plastic around each.
   - For a case you'll open often, M3 heat-set inserts need about 4.0 mm holes. That would be a future change; v5 doesn't have them.

### Orientation study: the body sliced 5 ways
Same ABS settings, PrusaSlicer auto organic supports (`gcode-cr5proh/slice_report.json`).

| Orientation | ABS | of it support | Time | Height | Bed contact |
|---|---|---|---|---|---|
| **Floor down (used)** | 24.11 g | 4.60 g | 4 h 13 m | 21.2 mm | **4029 mm²** |
| 45° about the long axis | 23.32 g | 3.30 g | 3 h 58 m | 53.9 mm | 0 mm² (stands on an edge) |
| 45° about the short axis | 24.81 g | 5.04 g | 4 h 34 m | 68.3 mm | 44 mm² |
| Corner down (45° + 35°) | 24.84 g | 5.62 g | 4 h 11 m | 86.2 mm | 0 mm² |
| Upside down | 23.79 g | 3.95 g | 4 h 07 m | 21.3 mm | 451 mm² (rim only) |

**Verdict: print floor-down.**
- **No real material saving from tilting.** The best tilt saves 0.8 g (3 %) on paper.
- **The tilted body stands on an edge.** ABS shrinks while it cools, so a part touching the bed along a line will lift off. Making it hold means a large raft or support fins, which costs back more than the 0.8 g.
- **Upside down won't print.** The 52 mm floor would have to bridge in mid-air.
- **The strongest direction already carries the main load.** Floor-down puts the layers along the case's length and width. Those are the directions that carry the big loads on a long flat box: flexing in a pocket, twisting, a drop on an end.
- **The weak direction is the 24.85 mm height.** That is where the screws clamp the lid on, in compression, which doesn't peel layers. The prying and squeezing loads on the side walls are covered by the thicker rims, the fillets and the 4 walls.
- **Holes and pegs print round** only in this orientation. Tilted, they come out stair-stepped ovals.

## Checks
- `final_check.txt`, `scripts/final_check_v5.py`: **62 pass, 2 warnings, 0 fail.** Covers meshes, battery, shrink, screws, assembly, printability and finger reach.
  - Warning 1: 6 one-line wall spots that JCMK has too, at the USB-C end.
  - Warning 2: ISO 10642 heads stand 0.21 mm proud; use DIN 7991 instead.
- `gcode_check.txt`, `scripts/gcode_check_v5.py`: **33 pass, 0 fail.** Covers bed limits, start sequence, temperatures, supports, end G-code and the zip contents.
- `gcode-cr5proh/support_map.png`: where the support goes, read from the G-code.

## Not verified without a test print
- Real ABS shrink on your printer: measure the lid first (see the checklist).
- PCB underside component height. The pack top now sits about 8.2 mm under the PCB (v4: 4.5 mm), so there is more room than before.
- SMA connector length behind the nut. The model allows up to 7 mm.
- The fingertip model is a 10 x 8 x 6 mm ellipsoid with 0.5 mm of give. Large fingers may still want a fingernail for the SD card.

## Sources
- Z-axis strength: [Griffith University study](https://research-repository.griffith.edu.au/server/api/core/bitstreams/4f73da36-309c-53fa-b1e2-481af2093345/content), [ITEGAM-JETIA](https://itegam-jetia.org/journal/index.php/jetia/article/view/3038), [UT Austin SFF symposium](https://utw10945.utweb.utexas.edu/sites/default/files/2016/076-Hernandez.pdf)
- Walls vs infill: [Snapmaker: wall thickness](https://www.snapmaker.com/blog/3d-printer-wall-thickness/), [DigiKey: how to make 3D prints stronger](https://www.digikey.com/en/maker/blogs/2025/how-to-make-3d-prints-stronger)
- 45° enclosures: [Hackaday: an alternative orientation for 3D-printed enclosures](https://hackaday.com/2024/02/02/an-alternative-orientation-for-3d-printed-enclosures/), [Elektor: enclosure at 45 degrees](https://www.elektormagazine.com/labs/3d-printing-an-electronics-enclosure-at-45-degrees-less-support)
- ABS settings: [Prusa: ABS](https://help.prusa3d.com/article/abs_2058), [All3DP: ABS bed temperature](https://all3dp.com/2/abs-print-bed-temperature-all-you-need-to-know/)
- Shrink: [3DSourced: shrinkage](https://www.3dsourced.com/guides/3d-print-shrinkage-pla-abs-petg/), [MatterHackers forum](https://forums.matterhackers.com/post/175), [Bambu Lab wiki: shrinkage](https://wiki.bambulab.com/en/knowledge-sharing/3d-prints-shrinkage)
- Supports: [Prusa: organic supports](https://help.prusa3d.com/article/organic-supports_480131), [Prusa: support material](https://help.prusa3d.com/en/article/support-material_1698/)
- Threads and inserts: [All3DP: threads and screws](https://all3dp.com/2/3d-printing-threads-and-screws-all-you-need-to-know/), [QIDI: heat-set inserts](https://qidi3d.com/blogs/guides/heat-set-inserts-3d-prints), [Accu: insert hole sizes](https://accu-components.com/us/p/488-threaded-insert-hole-size-charts-for-3d-printing-pla-petg-resin)
- Fillets and thin parts: [Stratasys FDM design guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf), [Printables: why thin parts break](https://www.printables.com/article/why-thin-3d-printed-parts-break-and-how-to-design-VNpn3Od)
- Printer: [Creality CR-5 Pro H](https://www.creality.com/products/creality-cr-5-pro-h-3d-printer), [CR-5 Pro H data sheet (Distrelec)](https://media.distrelec.com/Web/Downloads/_t/ds/CR5-Pro-H_eng_tds.pdf), [Creality wiki: send-print errors](https://wiki.creality.com/en/software/6-0/sendprint-error-code)
