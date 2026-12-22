"""Model template for 3d-printing-portfolio (Build123d / OpenCASCADE)."""

from pathlib import Path
import sys

# Ensure shared/python is importable when executed standalone
_REPO_ROOT = Path(__file__).resolve().parents[4]
_SHARED_PY = _REPO_ROOT / "shared" / "python"
if _SHARED_PY.exists() and str(_SHARED_PY) not in sys.path:
    sys.path.insert(0, str(_SHARED_PY))

from build123d import export_step, export_stl
from x2d_constants import BED_CHAMFER, WALL_STRUCTURAL
from primitives import rounded_tray, validate_x2d_bounds

# --- Parameters (mm) ---
PART_WIDTH = 60.0
PART_DEPTH = 40.0
PART_HEIGHT = 20.0
WALL_THICK = WALL_STRUCTURAL
FLOOR_THICK = 1.2  # Multiple of LAYER_H = 0.20
CORNER_R = 4.0
CHAMFER_BOTTOM = BED_CHAMFER
DUAL_NOZZLE = False


def build_model():
    """Construct and validate the parametric part."""
    model = rounded_tray(
        width=PART_WIDTH,
        depth=PART_DEPTH,
        height=PART_HEIGHT,
        wall=WALL_THICK,
        floor_h=FLOOR_THICK,
        corner_r=CORNER_R,
        bed_chamfer=CHAMFER_BOTTOM,
    )
    validate_x2d_bounds(model, dual=DUAL_NOZZLE)
    return model


part = build_model()

if __name__ == "__main__":
    exports_dir = Path(__file__).resolve().parent.parent / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(__file__).stem
    export_step(part, str(exports_dir / f"{stem}.step"))
    export_stl(part, str(exports_dir / f"{stem}.stl"))
    print(f"Exported {stem}.step and {stem}.stl to {exports_dir}")
