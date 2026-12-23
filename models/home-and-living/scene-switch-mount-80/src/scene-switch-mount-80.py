"""Montážní krytka pod scénický vypínač 80x80x3 mm.

Category: home-and-living
Purpose: Single-piece wall-mounting plate replacing an 81x81x3 mm bracket on a
         KU 68 flush wall box. Provides a large flat front face for attaching a
         magnetic 86x86 mm Zigbee scene switch while keeping the two Ø3.5 mm
         screw heads recessed below the front surface.
Target printer: Bambu Lab X2D (0.4 mm nozzle, 0.20 mm layer, Textured PEI)
CAD kernel: Build123d / OpenCASCADE
"""

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parents[4]
_SHARED_PY = _REPO_ROOT / "shared" / "python"
if _SHARED_PY.exists() and str(_SHARED_PY) not in sys.path:
    sys.path.insert(0, str(_SHARED_PY))

from build123d import (
    Axis,
    BuildPart,
    BuildSketch,
    Locations,
    Mode,
    Part,
    Plane,
    RectangleRounded,
    SlotCenterToCenter,
    chamfer,
    export_step,
    export_stl,
    extrude,
    loft,
)

from primitives import validate_x2d_bounds

# --- Outer plate envelope (mm) ---
PLATE_SIZE = 80.0
PLATE_THICK = 1.80          # Flat plate thickness on wall (9 layers @ 0.20 mm)
TOTAL_HEIGHT = 3.00         # Max total thickness incl. rear bosses into KU 68 (15 layers)
CORNER_R = 3.0
FRONT_CHAMFER = 0.50        # 45° bed chamfer on Textured PEI (Z = 0)

# --- Two vertical oblong screw slots (from caliper: 63.5 outer / 56.5 inner) ---
SCREW_PITCH_X = 60.0        # (63.5 + 56.5) / 2 = 60.0 mm center-to-center
SLOT_WIDTH = 3.60           # 3.50 mm nominal + 0.10 mm FDM hole compensation (56.4 / 63.6 mm)
SLOT_LENGTH_Y = 14.00       # Vertical leveling travel (±5.20 mm around center)
SLOT_SEP_Y = SLOT_LENGTH_Y - SLOT_WIDTH  # 10.40 mm center-to-center vertically

# --- Local recessed screw-head pockets (front, Z = 0..1.60) ---
POCKET_DEPTH = 1.60         # Leaves 1.40 mm (7 solid layers) clamping floor to Z = 3.00
POCKET_SEAT_W = 7.80        # Flat seat for ~6.8-7.0 mm screw head
POCKET_COLLAR_DROP = 0.20   # Extend subtraction past Z = 0 to avoid coplanar slivers
# Exact 45° flare: mouth width at Z = 0 is 7.80 + 2 * 1.60 = 11.00 mm
POCKET_START_W = POCKET_SEAT_W + 2.0 * (POCKET_DEPTH + POCKET_COLLAR_DROP)  # 11.40 mm

# --- Local rear reinforcement bosses (back, Z = 1.80..3.00, into KU 68 box) ---
REAR_BOSS_DROP = TOTAL_HEIGHT - PLATE_THICK  # 1.20 mm
REAR_BOSS_TOP_W = 9.60      # Matches flat seat + wall margin around screw head
REAR_BOSS_BASE_W = REAR_BOSS_TOP_W + 2.0 * REAR_BOSS_DROP  # 12.00 mm (exact 45° slope)


def build_mount_plate() -> Part:
    """Build the single-piece plate in print orientation (flat front face on Z = 0)."""
    half_pitch = SCREW_PITCH_X / 2.0

    with BuildPart() as bp:
        # 1. Main flat 80x80x1.80 mm plate (front gluing surface lies at Z = 0)
        with BuildSketch(Plane.XY):
            RectangleRounded(PLATE_SIZE, PLATE_SIZE, radius=CORNER_R)
        extrude(amount=PLATE_THICK)

        # 2. 45° perimeter chamfer on Textured PEI bed face before cutting pockets
        bottom_edges = bp.faces().sort_by(Axis.Z)[0].edges()
        chamfer(bottom_edges, length=FRONT_CHAMFER)

        # 3. Two local rear bosses (Z = 1.80..3.00) protruding into KU 68 cavity
        for sx in (-half_pitch, half_pitch):
            with BuildPart(mode=Mode.ADD):
                with BuildSketch(Plane.XY.offset(PLATE_THICK)):
                    with Locations((sx, 0.0)):
                        SlotCenterToCenter(SLOT_SEP_Y, REAR_BOSS_BASE_W, rotation=90)
                with BuildSketch(Plane.XY.offset(TOTAL_HEIGHT)):
                    with Locations((sx, 0.0)):
                        SlotCenterToCenter(SLOT_SEP_Y, REAR_BOSS_TOP_W, rotation=90)
                loft()

        # 4. Two local front recessed screw-head pockets (Z = 0..1.60, 45° flared walls)
        for sx in (-half_pitch, half_pitch):
            with BuildPart(mode=Mode.SUBTRACT):
                with BuildSketch(Plane.XY.offset(-POCKET_COLLAR_DROP)):
                    with Locations((sx, 0.0)):
                        SlotCenterToCenter(SLOT_SEP_Y, POCKET_START_W, rotation=90)
                with BuildSketch(Plane.XY.offset(POCKET_DEPTH)):
                    with Locations((sx, 0.0)):
                        SlotCenterToCenter(SLOT_SEP_Y, POCKET_SEAT_W, rotation=90)
                loft()

        # 5. Two plain vertical oblong through-slots (3.60 x 14.00 mm, no keyhole bulge)
        for sx in (-half_pitch, half_pitch):
            with BuildSketch(Plane.XY.offset(-0.5)):
                with Locations((sx, 0.0)):
                    SlotCenterToCenter(SLOT_SEP_Y, SLOT_WIDTH, rotation=90)
            extrude(amount=TOTAL_HEIGHT + 1.0, mode=Mode.SUBTRACT)

    solids = bp.part.solids()
    result = solids[0] if len(solids) == 1 else bp.part
    result.label = "scene-switch-mount-80"

    dims = validate_x2d_bounds(result, dual=True)
    assert abs(dims[0] - PLATE_SIZE) < 0.01, f"Unexpected X size: {dims[0]}"
    assert abs(dims[1] - PLATE_SIZE) < 0.01, f"Unexpected Y size: {dims[1]}"
    assert abs(dims[2] - TOTAL_HEIGHT) < 0.01, f"Unexpected Z size: {dims[2]}"
    return result


part = build_mount_plate()

if __name__ == "__main__" and Path(sys.argv[0]).resolve() == Path(__file__).resolve():
    exports_dir = Path(__file__).resolve().parent.parent / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(__file__).stem

    fresh_part = build_mount_plate()
    export_step(fresh_part, str(exports_dir / f"{stem}.step"))
    export_stl(fresh_part, str(exports_dir / f"{stem}.stl"))
    bb = fresh_part.bounding_box().size
    print(f"Exported {stem}.step & .stl ({bb.X:.2f} x {bb.Y:.2f} x {bb.Z:.2f} mm)")
