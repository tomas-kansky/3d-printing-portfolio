"""Bambu Lab X2D hardware constants & calibrated DFAM defaults (mm)."""

# --- Build volumes (X, Y, Z) in mm ---
X2D_SINGLE_MAX = (256.0, 256.0, 260.0)
X2D_DUAL_MAX = (235.5, 256.0, 256.0)

# --- Nozzle & layer defaults (0.4 mm hardened steel, Textured PEI) ---
NOZZLE_DIA = 0.4
LINE_WIDTH = 0.42
LAYER_H = 0.20

# --- Default 45-deg bottom chamfer on Textured PEI to avoid elephant's foot ---
BED_CHAMFER = 0.6

# --- Recommended radial clearances (per side, in mm) ---
# Update here & in docs/PRINTER_X2D.md after calibration prints.
CLEARANCE_PRESS = 0.08  # Bearings, permanent dowel pins
CLEARANCE_SNUG = 0.15   # Friction-fit lids, tight sockets
CLEARANCE_SLIDE = 0.22  # Drawers, removable covers, sliders
CLEARANCE_PIP = 0.32    # Print-in-place hinges and joints

# --- Minimum recommended wall / shell thicknesses (mm) ---
WALL_LIGHT = 1.25       # ~3 perimeters
WALL_STRUCTURAL = 1.65  # ~4 perimeters
WALL_HEAVY = 2.50       # ~6 perimeters

# --- Metric fastener clearance hole diameters (mm) ---
M2_CLEAR = 2.3
M2_5_CLEAR = 2.8
M3_CLEAR = 3.4
M4_CLEAR = 4.5
M5_CLEAR = 5.5
M6_CLEAR = 6.6

# --- Metric self-tapping pilot hole diameters in PLA/PETG (mm) ---
M2_TAP = 1.75
M2_5_TAP = 2.2
M3_TAP = 2.75
M4_TAP = 3.65
M5_TAP = 4.5

# --- Hex nut pocket across flats (mm, includes clearance) ---
M2_NUT_AF = 4.25
M2_5_NUT_AF = 5.25
M3_NUT_AF = 5.75
M4_NUT_AF = 7.25
M5_NUT_AF = 8.25

# --- Brass heat-set insert pilot diameters (verify against your insert spec!) ---
M3_INSERT_DIA = 4.1
M4_INSERT_DIA = 5.7
