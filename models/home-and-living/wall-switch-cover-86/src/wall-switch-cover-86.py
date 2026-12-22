"""Krycí krabička místo vypínače 86x86 mm (2-part snap-fit cover).

Category: home-and-living
Target printer: Bambu Lab X2D (0.4 mm nozzle, 0.20 mm layer, Textured PEI, 0 supports)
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
    Box,
    BuildPart,
    BuildSketch,
    Compound,
    Locations,
    Mode,
    Part,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    SlotCenterToCenter,
    chamfer,
    export_step,
    export_stl,
    extrude,
)

from primitives import validate_x2d_bounds

# --- Outer envelope & cover parameters (mm) ---
BOX_SIZE = 86.0
TOTAL_DEPTH = 14.0
OUTER_CORNER_R = 4.0

LID_WALL = 2.20
LID_FRONT_THICK = 2.00
LID_FRONT_CHAMFER = 0.80

FIT_CLEARANCE = 0.20
AXIAL_CLEARANCE = 0.20

# --- Derived mating dimensions (mm) ---
LID_INNER_SIZE = BOX_SIZE - 2.0 * LID_WALL       # 81.60
LID_INNER_R = OUTER_CORNER_R - LID_WALL          # 1.80
BASE_SIZE = LID_INNER_SIZE - 2.0 * FIT_CLEARANCE  # 81.20
BASE_CORNER_R = 2.00
BASE_HEIGHT = TOTAL_DEPTH - LID_FRONT_THICK - AXIAL_CLEARANCE  # 11.80

# --- Wall base structure (mm) ---
BASE_FLOOR_THICK = 2.40
BASE_RIM_WALL = 2.40
BASE_BED_CHAMFER = 0.50

# --- Wall mounting screw slots (2x Ø3.5 mm pan-head screws, ~60 mm pitch) ---
SCREW_SLOT_X_MIN = 26.5
SCREW_SLOT_X_MAX = 33.0  # 53.0 - 66.0 mm center-to-center pitch
SCREW_SLOT_CENTER_X = 0.5 * (SCREW_SLOT_X_MIN + SCREW_SLOT_X_MAX)  # 29.75
SCREW_SLOT_SEP = SCREW_SLOT_X_MAX - SCREW_SLOT_X_MIN               # 6.50
SCREW_SLOT_H = 4.4       # Ø3.5 shaft + ±0.45 mm leveling play
SCREW_CBORE_H = 8.8      # Pan-head clearance (~7.0 mm head + play)
SCREW_WEB_THICK = 2.20   # Solid clamping floor under screw head
SCREW_BOSS_H = 5.40      # 3.20 mm counterbore depth for pan head
BOSS_PAD_Y = 16.0
BOSS_INNER_X = 18.0
BOSS_OUTER_X = BASE_SIZE / 2.0 - 2.0  # 38.60 (merges into 2.40 mm rim wall)

# --- Central wire / Wago pass-through opening (mm) ---
WIRE_CUTOUT_W = 32.0
WIRE_CUTOUT_H = 48.0
WIRE_CUTOUT_R = 6.0

# --- 45° support-free snap-fit latches (2x Top +Y, 2x Bottom -Y) ---
SNAP_X_OFFSET = 20.0
SNAP_TAB_W = 13.6
SNAP_RELIEF_SLOT_W = 1.6
SNAP_BEAD_W = 12.4
SNAP_GROOVE_W = 14.0
SNAP_PROTRUSION = 0.65
SNAP_GROOVE_DEPTH = 0.75

# --- Discreet bottom flat-screwdriver release notches (mm) ---
PRY_NOTCH_W = 6.0
PRY_NOTCH_H = 1.4

# --- Print-plate spacing (mm) ---
PRINT_PLATE_OFFSET_X = 48.0


def build_lid() -> Part:
    """Build outer snap-fit cover in print orientation (front face on Z = 0)."""
    y_in = LID_INNER_SIZE / 2.0  # 40.80

    with BuildPart() as bp:
        # Outer shell
        with BuildSketch(Plane.XY):
            RectangleRounded(BOX_SIZE, BOX_SIZE, radius=OUTER_CORNER_R)
        extrude(amount=TOTAL_DEPTH)

        # Front perimeter chamfer (on bed at Z = 0) before cutting interior pocket
        bottom_edges = bp.faces().sort_by(Axis.Z)[0].edges()
        chamfer(bottom_edges, length=LID_FRONT_CHAMFER)

        # Hollow interior pocket leaving 2.0 mm front face
        with BuildSketch(Plane.XY.offset(LID_FRONT_THICK)):
            RectangleRounded(LID_INNER_SIZE, LID_INNER_SIZE, radius=LID_INNER_R)
        extrude(amount=TOTAL_DEPTH - LID_FRONT_THICK + 1.0, mode=Mode.SUBTRACT)

        # 4 inward 45° snap-fit beads (z_print = 10.00..12.20 -> z_wall = 1.80..4.00)
        for sx in (-SNAP_X_OFFSET, SNAP_X_OFFSET):
            # +Y inner wall (becomes -Y bottom wall after flip)
            with BuildSketch(Plane.YZ.offset(sx)):
                Polygon(
                    (y_in + 0.05, 10.00),
                    (y_in - SNAP_PROTRUSION, 10.00 + SNAP_PROTRUSION),
                    (y_in - SNAP_PROTRUSION, 12.20 - SNAP_PROTRUSION),
                    (y_in + 0.05, 12.20),
                    align=None,
                )
            extrude(amount=SNAP_BEAD_W / 2.0, both=True, mode=Mode.ADD)

            # -Y inner wall (becomes +Y top wall after flip)
            with BuildSketch(Plane.YZ.offset(sx)):
                Polygon(
                    (-(y_in + 0.05), 10.00),
                    (-(y_in - SNAP_PROTRUSION), 10.00 + SNAP_PROTRUSION),
                    (-(y_in - SNAP_PROTRUSION), 12.20 - SNAP_PROTRUSION),
                    (-(y_in + 0.05), 12.20),
                    align=None,
                )
            extrude(amount=SNAP_BEAD_W / 2.0, both=True, mode=Mode.ADD)

        # 2 bottom screwdriver pry notches (+Y rim in print pose -> -Y floor-facing rim on wall)
        notch_y = y_in + LID_WALL / 2.0
        for sx in (-SNAP_X_OFFSET, SNAP_X_OFFSET):
            with BuildSketch(Plane.XY.offset(TOTAL_DEPTH - PRY_NOTCH_H)):
                with Locations((sx, notch_y)):
                    Rectangle(PRY_NOTCH_W, LID_WALL + 0.8)
            extrude(amount=PRY_NOTCH_H + 0.5, mode=Mode.SUBTRACT)

    solids = bp.part.solids()
    lid_part = solids[0] if len(solids) == 1 else bp.part
    lid_part.label = "lid"
    return lid_part


def build_base() -> Part:
    """Build wall-mounting base plate in print & wall orientation (back face on Z = 0)."""
    y_out = BASE_SIZE / 2.0            # 40.60
    inner_cav = BASE_SIZE - 2.0 * BASE_RIM_WALL  # 76.40
    boss_w = BOSS_OUTER_X - BOSS_INNER_X
    boss_cx = 0.5 * (BOSS_INNER_X + BOSS_OUTER_X)

    with BuildPart() as bp:
        # Outer body
        with BuildSketch(Plane.XY):
            RectangleRounded(BASE_SIZE, BASE_SIZE, radius=BASE_CORNER_R)
        extrude(amount=BASE_HEIGHT)

        # Bottom outer chamfer to prevent Textured PEI elephant's foot
        bottom_edges = bp.faces().sort_by(Axis.Z)[0].edges()
        chamfer(bottom_edges, length=BASE_BED_CHAMFER)

        # Main interior cavity above 2.40 mm floor
        with BuildSketch(Plane.XY.offset(BASE_FLOOR_THICK)):
            RectangleRounded(inner_cav, inner_cav, radius=0.8)
        extrude(amount=BASE_HEIGHT - BASE_FLOOR_THICK + 1.0, mode=Mode.SUBTRACT)

        # Left & right reinforced screw boss pads (Z = 0..5.40)
        for sign in (-1.0, 1.0):
            with BuildSketch(Plane.XY):
                with Locations((sign * boss_cx, 0.0)):
                    RectangleRounded(boss_w, BOSS_PAD_Y, radius=2.0)
            extrude(amount=SCREW_BOSS_H, mode=Mode.ADD)

        # Central wire / Wago pass-through cutout through floor
        with BuildSketch(Plane.XY.offset(-0.5)):
            RectangleRounded(WIRE_CUTOUT_W, WIRE_CUTOUT_H, radius=WIRE_CUTOUT_R)
        extrude(amount=BASE_FLOOR_THICK + 1.5, mode=Mode.SUBTRACT)

        # Left & right Ø3.5 mm horizontal oblong screw slots (53-66 mm pitch)
        for sign in (-1.0, 1.0):
            cx = sign * SCREW_SLOT_CENTER_X
            with BuildSketch(Plane.XY.offset(-0.5)):
                with Locations((cx, 0.0)):
                    SlotCenterToCenter(SCREW_SLOT_SEP, SCREW_SLOT_H)
            extrude(amount=SCREW_BOSS_H + 1.5, mode=Mode.SUBTRACT)

            # Pan-head counterbore above 2.20 mm solid clamping web
            with BuildSketch(Plane.XY.offset(SCREW_WEB_THICK)):
                with Locations((cx, 0.0)):
                    SlotCenterToCenter(SCREW_SLOT_SEP, SCREW_CBORE_H)
            extrude(amount=SCREW_BOSS_H - SCREW_WEB_THICK + 1.5, mode=Mode.SUBTRACT)

        # 4 cantilever spring tabs: relief slots, lead-in bevels & 45° detent grooves
        for sx in (-SNAP_X_OFFSET, SNAP_X_OFFSET):
            for y_sign in (-1.0, 1.0):
                # 2 vertical relief slots isolating the 13.6 mm spring tab
                for x_sign in (-1.0, 1.0):
                    slot_x = sx + x_sign * (SNAP_TAB_W / 2.0 + SNAP_RELIEF_SLOT_W / 2.0)
                    slot_y = y_sign * (y_out - BASE_RIM_WALL / 2.0)
                    with BuildSketch(Plane.XY.offset(BASE_FLOOR_THICK)):
                        with Locations((slot_x, slot_y)):
                            Rectangle(SNAP_RELIEF_SLOT_W, BASE_RIM_WALL + 1.6)
                    extrude(amount=BASE_HEIGHT - BASE_FLOOR_THICK + 1.0, mode=Mode.SUBTRACT)

                # Top outer lead-in bevel (1.0 mm x 45°) for smooth lid snap-on
                with BuildSketch(Plane.YZ.offset(sx)):
                    Polygon(
                        (y_sign * (y_out - 1.00), BASE_HEIGHT + 0.05),
                        (y_sign * (y_out + 0.20), BASE_HEIGHT + 0.05),
                        (y_sign * (y_out + 0.20), BASE_HEIGHT - 1.15),
                        align=None,
                    )
                extrude(amount=SNAP_GROOVE_W / 2.0, both=True, mode=Mode.SUBTRACT)

                # 45° trapezoidal detent groove (z_wall = 1.40..4.40, depth to |y| = 39.85)
                y_groove_in = y_out - SNAP_GROOVE_DEPTH
                with BuildSketch(Plane.YZ.offset(sx)):
                    Polygon(
                        (y_sign * (y_out + 0.20), 1.40),
                        (y_sign * y_groove_in, 1.40 + (y_out + 0.20 - y_groove_in)),
                        (y_sign * y_groove_in, 4.40 - (y_out + 0.20 - y_groove_in)),
                        (y_sign * (y_out + 0.20), 4.40),
                        align=None,
                    )
                extrude(amount=SNAP_GROOVE_W / 2.0, both=True, mode=Mode.SUBTRACT)

    solids = bp.part.solids()
    base_part = solids[0] if len(solids) == 1 else bp.part
    base_part.label = "base"
    return base_part


def build_assembled(base: Part | None = None, lid: Part | None = None) -> Compound:
    """Assemble cover onto base in wall-mounted resting pose (Z = 0 is wall)."""
    b = base if base is not None else build_base()
    l = lid if lid is not None else build_lid()
    lid_mounted = Pos(0.0, 0.0, TOTAL_DEPTH) * Rot(180.0, 0.0, 0.0) * l
    lid_mounted.label = "lid"
    b.label = "base"
    asm = Compound(label="wall-switch-cover-86", children=[b, lid_mounted])
    validate_x2d_bounds(asm, dual=True)
    return asm


def build_print_plate(base: Part | None = None, lid: Part | None = None) -> Compound:
    """Place both parts flat side-by-side in zero-support Bambu Lab X2D print pose."""
    b = base if base is not None else build_base()
    l = lid if lid is not None else build_lid()
    b_plate = Pos(-PRINT_PLATE_OFFSET_X, 0.0, 0.0) * b
    l_plate = Pos(PRINT_PLATE_OFFSET_X, 0.0, 0.0) * l
    b_plate.label = "base"
    l_plate.label = "lid"
    plate = Compound(label="wall-switch-cover-86-print-plate", children=[b_plate, l_plate])
    validate_x2d_bounds(plate, dual=True)
    return plate


# Module-level assembly for MCP inspection (cadquery_or_build123d_execute)
base_part = build_base()
lid_part = build_lid()
part = build_assembled(base_part, lid_part)


if __name__ == "__main__" and Path(sys.argv[0]).resolve() == Path(__file__).resolve():
    exports_dir = Path(__file__).resolve().parent.parent / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    slug = "wall-switch-cover-86"

    # Build unparented shapes so build123d export_step writes full XCAF geometry
    targets = [
        (f"{slug}-base", build_base()),
        (f"{slug}-lid", build_lid()),
        (f"{slug}-print-plate", build_print_plate()),
        (slug, build_assembled()),
    ]
    for name, shape in targets:
        export_step(shape, str(exports_dir / f"{name}.step"))
        export_stl(shape, str(exports_dir / f"{name}.stl"))
        bb = shape.bounding_box().size
        print(f"Exported {name}.step & .stl ({bb.X:.2f} x {bb.Y:.2f} x {bb.Z:.2f} mm)")
