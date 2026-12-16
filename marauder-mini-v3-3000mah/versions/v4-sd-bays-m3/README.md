# v4: service bays for SD and power switch, v8-size M3 screws, PCB held by the case

Built from JCMK's official Mini v3 STLs, same pipeline as v2/v3. Outer size 55.1 x 75.86 x 21.15 mm. The lid is still 3.6 mm thick and the screen window and joystick hole are JCMK's.

![preview](preview_v4.png)

## The problem v4 fixes
With the PCB centred in a 55 mm case, the microSD slot and power switch on the PCB's left edge end up about 7 mm inside the outer wall. v3 bridged that gap with a shelf and a printed lever, but the card still sat 7 mm deep and needed a tool to push in and tweezers to pull out.

v4 fixes it with **service bays**. Between Z = -13 and +21.5 the case steps back on both sides to JCMK's original Mini wall. The slot, switch and three side holes keep their stock JCMK geometry (checked: 0.0 mm2 difference in 46 cross-sections per side). The SD card and switch work exactly like stock, with the PCB and screen still centred.

## What changed from v3
| Area | v3 | v4 |
|---|---|---|
| microSD | shelf, card 7 mm inside the wall | left bay: card goes into JCMK's own slot, flush with the bay wall. Bay is open from the side and above, with a 0.8 mm lead-in on the floor lip |
| Power switch | printed lever (dimensions guessed) | left bay: JCMK's own switch notch. Lever dropped |
| 3 holes on the +X wall | 7 mm guide block + filament pins | right bay: JCMK's own wall and holes |
| Screws | 4x M2 self-tapping in towers | 4x **M3 flat-head (countersunk), Marauder v8 spec**: lid 3.3 mm clearance + 90 deg countersink to 6.3 mm (head sits flush), body 3.0 mm thread-forming hole, 12.85 mm deep. Corner columns from the floor up, 2.1 mm plastic round each hole, at (+-22.9, +-33.0), outside the PCB |
| PCB retention | pads + tower faces + lid | the same, plus JCMK's side ledges in the bays and 4 printed **1.9 mm pegs** that drop into the PCB's own corner holes (they locate it, no screw goes through it) |
| Battery position | Z -25.5..25.5 | Z -22.2..28.8 (3.3 mm toward USB-C) so each SMA has room behind its nut for the pigtail to bend |
| End faces | 0.6 mm flat band near the corners (from the widening) | flat to the corners, corners R2.5 |
| SMA ports | X=+-14 | unchanged, X=+-14 |

## Why not the v8 shell itself
The v8 body is 73 x 101 x 30 mm with an 8.4 mm faceplate built round a 2.8 in screen. The Mini PCB would sit loose in it, and the footprint would grow about 75 % over this case. What v4 takes from the v8 is its screw system (M3 flat head, 3.3 clearance, 90 deg countersink, 3.0 mm thread-forming hole), the screw columns outside the PCB, and the PCB held by the case. The v8 gets SD access by keeping the PCB edge at the wall, and the bays do the same for the Mini.

## Parts
- 4x M3 flat-head screws (ISO 10642 / DIN 7991), **10 or 12 mm** (16 mm max). These are the same type as the v8 screws.
- 2x SMA female bulkhead with u.FL/IPEX pigtail, for WiFi and the external GPS antenna (1/4-36 thread, 5/16 in nut). The model allows up to 7 mm of connector body behind the nut.
- JCMK 3000 mAh pack, 10 x 51 x 51 mm. The stock ceramic GPS patch is not used (external GPS antenna on the SMA).

## Print
- **Body:** open side up, 4+ walls. Needs supports **only under the two bay floors**: they overhang the battery cavity by about 8 mm. Use paint-on or "everywhere" supports.
- **Lid:** face down, no supports.
- If an M3 screw is very tight, run a 3.0 mm drill through the hole once. Don't open it up further.

## Assembly
Battery in (it sits between the floor ribs), then plug it into the PCB. Seat the PCB with the 4 pegs in its corner holes. Fit the SMAs and connect the pigtails. Put the lid on (its SD and switch tabs drop into the bay notches) and drive the 4 M3 screws.

## Checks run (`scripts/verify5.py`, full output in `verify_v4.txt`): 60/60 pass
- Both parts watertight, one body each. Lid Y range is the same as JCMK's (3.6 mm plate)
- Lid has exactly 4 holes: 3.3 mm, with 6.2 mm countersinks, 0.8 mm of lid left outside each rim. Body has exactly 4 blind 3.0 mm holes, 2.1 mm wall round each, old M2 pilots gone
- M3x12 and M3x16 flat heads pass the lid cleanly and fit the 3.0 mm hole. Thread engagement is 8.4 mm and 12.4 mm, and the tip stays above the hole bottom
- Interference 0.0 mm3: lid vs body, battery vs body and lid, SMA thread/nut/rear body vs body, battery, PCB and lid. A 0.4 mm clearance shell all round the battery is also clear
- microSD (11 x 15 x 1) swept from 30 mm outside the case to seated: 0 interference. Seated card sits under the PCB. Both bays are open from the side and from above
- Bay wall + lid sections match JCMK's original (max XOR 0.0 mm2). Switch actuator envelope is clear. Pin paths through the 3 right-wall holes are clear
- USB-C end wall, screen window and joystick zone match JCMK's original (XOR 0.0 mm2)
- PCB: 99.6 mm2 of support under it, 1343.8 mm2 of lid face on top, 4 pegs, X stops at 19.3 mm (PCB edge 18.9 mm)
- The PCB box touches the pocket corner radius by 0.07 mm3. The real PCB corners are rounded

## Not verified (no test print, no PCB model)
- SMA rear length: the model allows up to 7 mm of connector body behind the nut. Longer connectors would hit the battery
- PCB hole size is assumed to be at least 2.2 mm. The pegs are 1.9 mm, and you can snip them off if they don't fit
- PCB underside component height: the battery top is 4.5 mm under the PCB (DEEP = 3, the same as v2/v3)
- The card and switch positions come from JCMK's own notches, so they match stock by construction
