# v3: PCB held by the case (no screws through the PCB), SD and switch reachable from the side

Built from v2 (`versions/v2-four-screw/`). Same 55.1 mm outer width, same 3.6 mm lid, same screen window and joystick hole as JCMK's original.

## What changed from v2
| Area | v2 | v3 |
|---|---|---|
| Lid screws | 4, through the PCB holes at (+-16.6, +-34.4) | 4, in corner towers OUTSIDE the PCB at (+-23.05, +-34.4). Old holes filled |
| PCB retention | screws + posts | 4 corner pads under the PCB, tower faces at X=+-19.35 (JCMK's own PCB pocket width) and the end walls locate it, lid clamps it. PCB holes unused |
| Screw pockets | blind 1.7 mm in the PCB posts | blind 1.7 mm, 9 mm deep, in the towers (wall around each pocket 1.9 mm) |
| SD card | sealed, needed opening the case | side slot kept. A shelf (floor at Y=9.0, 0.6 mm side lips, 11.5 mm wide) carries the card across the 7 mm gap to the socket |
| Power switch | not reachable | shelf plus a printed lever (`SwitchLever`) that rides on it and reaches the slide actuator |
| 3 small holes, +X wall | useless (7 mm from PCB edge) | 6.9 mm long guide block behind them with 2.2 mm holes. Use 1.75 mm filament pieces as pins or light pipes |
| SMA ports | X=+-22.3 | X=+-14.0 (closer in), original Y and nut orientation, clear of towers (0.5 mm), PCB and battery |
| USB-C | centred | unchanged and still centred on the PCB |

## Files
- `MarauderMiniv3-Top-3000mAh-v3.stl` lid
- `MarauderMiniv3-Bottom-3000mAh-v3.stl` body
- `MarauderMiniv3-SwitchLever-v3.stl` small part, 32 mm3, print flat
- `review_v3.png` section sheet

## Bill of parts
- 4x M2 self-tapping screws, 8 to 10 mm (the ones already in your case are fine)
- 2x SMA bulkhead with u.FL pigtail, 1x JCMK 3000 mAh pack (10 x 51 x 51)
- Short pieces of 1.75 mm filament for the +X wall pins (cut to reach the PCB edge)

## Print notes
- Body: Y is up in the file. Needs supports, and only under the three side shelves (inside the cavity above the battery area). Use 4+ walls
- Lid: top face down on the bed. Lever: flat
- Print the lever first (tiny, 20 minutes) and test it on the real switch before printing the big parts again

## Checks run (script `scripts/verify4.py`, `verify4b.py`)
- Both parts watertight, one body each
- Lid has exactly 4 holes, at the new spots. Body has exactly 4 pockets, at the new spots
- Lid vs body 0.0 mm3, battery box vs body or lid 0.0 mm3, SMA nuts vs PCB, battery and body 0.0 mm3
- microSD card swept from outside the case to seated: 0 interference with body or lid
- Lever swept +-1.0 mm: 0 interference. 1.75 mm filament through all three +X holes: 0 interference
- Screen window and joystick hole in the central lid region identical to v2 (0.0 mm3 difference)
- PCB box touches the pocket corners by 0.03 mm (about 0.07 mm3 total). Real PCB corners are rounded

## NOT verified (no test print, no PCB model)
- Card height and socket centre are inferred from JCMK's slot (floor 9.0, lid tab 10.95, slot centre Z=-1.9)
- Switch actuator width, height and travel are guessed. Lever fork is 1.4 mm wide, travel +-1.0 mm. Trim or reprint after measuring with calipers
- The 3 holes on the +X wall are assumed to be button or LED access at Y=10.5. Pin length depends on what is behind them
- PCB underside component heights (DEEP=3 is still a guess)
- Shelves are cantilevers and print on supports. If supports leave a rough floor, sand the card path
