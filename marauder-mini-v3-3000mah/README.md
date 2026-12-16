# Marauder Mini v3 case for the JCMK 3000mAh battery

Modified from JCMK's official STLs (justcallmekoko/ESP32Marauder, `mechanical/Marauder Mini v3`).

- Outer width 55.1 mm (original 40.3 mm), inner cavity 52.6 mm for the 10 x 51 x 51 mm pack
- Body 3 mm deeper below the PCB (battery top sits 4.5 mm under the PCB)
- PCB corner screw posts unchanged, so the PCB mounts as in the original
- Two extra lid screws at the USB-end corners
- SMA ports moved from X=7.6 to X=22.3 mm (6.6 mm bore, 8.4 mm AF nut pocket)
- SD cutout filled, screen window and lid thickness unchanged

Untested: no test print or PCB fit check yet. `DEEP` in `scripts/build2.py` sets the extra depth.
Scripts need the original JCMK STLs in `orig/` (trimesh, manifold3d, shapely).
