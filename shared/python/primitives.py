"""Reusable DFAM-friendly Build123d primitives for Bambu Lab X2D."""

from build123d import (
    Axis,
    BuildPart,
    BuildSketch,
    Mode,
    Part,
    Plane,
    RectangleRounded,
    Shape,
    chamfer,
    extrude,
)

from x2d_constants import (
    BED_CHAMFER,
    WALL_STRUCTURAL,
    X2D_DUAL_MAX,
    X2D_SINGLE_MAX,
)


def validate_x2d_bounds(shape: Shape, dual: bool = False) -> tuple[float, float, float]:
    """Verify a shape fits within the Bambu Lab X2D build volume.

    Returns (size_x, size_y, size_z) in mm; raises ValueError if exceeded.
    """
    max_x, max_y, max_z = X2D_DUAL_MAX if dual else X2D_SINGLE_MAX
    bb = shape.bounding_box().size
    dims = (float(bb.X), float(bb.Y), float(bb.Z))
    mode_label = "dual-nozzle" if dual else "single-nozzle"

    if dims[0] > max_x or dims[1] > max_y or dims[2] > max_z:
        raise ValueError(
            f"Model size {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} mm exceeds "
            f"Bambu Lab X2D {mode_label} limit {max_x} x {max_y} x {max_z} mm."
        )
    return dims


def rounded_tray(
    width: float,
    depth: float,
    height: float,
    wall: float = WALL_STRUCTURAL,
    floor_h: float = 1.2,
    corner_r: float = 4.0,
    bed_chamfer: float = BED_CHAMFER,
) -> Part:
    """Create an open-top rectangular tray with rounded vertical corners.

    Applies an optional 45-degree bottom chamfer for clean Textured PEI first layers.
    """
    if width <= 2 * wall or depth <= 2 * wall:
        raise ValueError("width and depth must exceed 2 * wall.")
    if height <= floor_h:
        raise ValueError("height must exceed floor_h.")

    outer_r = max(0.0, min(corner_r, min(width, depth) / 2.0 - 0.1))
    inner_w = width - 2.0 * wall
    inner_d = depth - 2.0 * wall
    inner_r = max(0.0, min(outer_r - wall, min(inner_w, inner_d) / 2.0 - 0.1))

    with BuildPart() as bp:
        with BuildSketch(Plane.XY):
            RectangleRounded(width, depth, radius=outer_r)
        extrude(amount=height)

        with BuildSketch(Plane.XY.offset(floor_h)):
            RectangleRounded(inner_w, inner_d, radius=inner_r)
        extrude(amount=height - floor_h + 1.0, mode=Mode.SUBTRACT)

        max_safe_chamfer = min(floor_h, wall) * 0.8
        if bed_chamfer > 0.0 and bed_chamfer < max_safe_chamfer:
            bottom_edges = bp.edges().filter_by(Plane.XY)
            if bottom_edges:
                chamfer(bottom_edges, length=bed_chamfer)

    return bp.part
