"""Silueta Audi A7 / S7 na zeď (3 barvy PLA pro Bambu Lab X2D + AMS 2 Pro).

Category: art-and-gifts
Source: Clean anonymized monochrome stencil `src/audi-a7-stencil.png` (no license plate).
Structure (3.00 mm total thickness, face-up print orientation, Z = 0 on Textured PEI):
  - Z = 0.00 .. 2.20 mm (11 layers @ 0.20 mm): 100% solid Black PLA (bulletproof bed adhesion)
  - Z = 2.20 .. 3.00 mm ( 4 layers @ 0.20 mm): 3-color flush inlay:
      * body_black   - Connected Audi A7 C7 silhouette + underline bar + S7 emblem frame
      * accent_red   - Audi Sport slanted red parallelogram inside S7 emblem
      * accent_white - S7 letters + 4 interlocking Audi rings on the Singleframe grille
"""

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parents[4]
_SHARED_PY = _REPO_ROOT / "shared" / "python"
if _SHARED_PY.exists() and str(_SHARED_PY) not in sys.path:
    sys.path.insert(0, str(_SHARED_PY))

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import contourpy
from shapely.geometry import LineString, MultiPolygon, Polygon, box
from shapely.affinity import rotate, scale, skew, translate
from shapely.ops import unary_union

from build123d import (
    Color,
    Compound,
    Face,
    Solid,
    Wire,
    export_step,
    export_stl,
    extrude,
)

from primitives import validate_x2d_bounds

# --- Global dimensions (mm) ---
CAR_WIDTH_MM = 200.0
TOTAL_Z = 3.00          # 15 layers @ 0.20 mm
BASE_Z = 2.20           # 11 layers solid black base
INLAY_Z = TOTAL_Z - BASE_Z  # 0.80 mm (4 opaque top color layers)

# --- Stencil conditioning ---
THRESHOLD = 160
DILATE_RADIUS_PX = 1    # ~0.18 mm radial thickening -> crisp open spokes & grille slats
GAUSS_SIGMA = 0.65
SIMPLIFY_TOL_MM = 0.28
MIN_HOLE_AREA_MM2 = 1.0

# --- Underline bar connecting front-left and front-right tires (mm) ---
BAR_X0 = 73.0
BAR_X1 = 183.0
BAR_Y0 = -2.0
BAR_Y1 = 1.2
BAR_RIGHT_TIE_X = 174.5
BAR_RIGHT_TIE_Y_TOP = 8.4
BAR_RIGHT_TIE_W = 3.2

# --- 4 white Audi rings on Singleframe grille (measured from stencil) ---
RINGS_CENTER = (164.5, 40.3)
RING_R_OUT = 3.15
RING_R_IN = 2.00        # 1.15 mm crisp stroke
RING_SPACING = 3.95
RING_X_SCALE = 0.90     # Slight perspective foreshortening to match grille
RING_ANGLE_DEG = 2.0    # Match grille slat angle
RING_BACKING_BUF = 0.85

# --- Parametric Audi S7 badge below underline bar ---
BADGE_ORIGIN_X = 109.5
BADGE_BASE_Y = -17.8
RHOMBUS_W = 11.4
RHOMBUS_H = 14.8
RHOMBUS_SLANT = 4.6     # ~17° Audi Sport lean right
BADGE_OUTLINE_GAP = 1.05
BADGE_FRAME_PAD = 1.65

# --- Filament RGB preview colors ---
COLOR_BLACK = Color(0.11, 0.11, 0.12)
COLOR_RED = Color(0.84, 0.09, 0.12)
COLOR_WHITE = Color(0.96, 0.96, 0.96)

STENCIL_PATH = Path(__file__).resolve().parent / "audi-a7-stencil.png"
SCRATCH_2D_PNG = Path(__file__).resolve().parent.parent / "assets" / "audi-a7-2d-check.png"


def _disk_kernel(radius: int) -> np.ndarray:
    y, x = np.ogrid[-radius : radius + 1, -radius : radius + 1]
    return (x * x + y * y) <= (radius * radius)


def _draw_thick_segment(mask: np.ndarray, p0: tuple[int, int], p1: tuple[int, int], radius_px: int) -> None:
    """Draw a rounded thick segment directly onto a boolean numpy mask."""
    h, w = mask.shape
    r0, c0 = p0
    r1, c1 = p1
    steps = max(2, int(np.hypot(r1 - r0, c1 - c0) * 2))
    rs = np.linspace(r0, r1, steps)
    cs = np.linspace(c0, c1, steps)
    rad_sq = radius_px * radius_px
    dr = np.arange(-radius_px, radius_px + 1)
    dc = np.arange(-radius_px, radius_px + 1)
    for r, c in zip(rs, cs):
        ri, ci = int(round(r)), int(round(c))
        for rr in dr:
            ny = ri + rr
            if ny < 0 or ny >= h:
                continue
            for cc in dc:
                if rr * rr + cc * cc > rad_sq:
                    continue
                nx = ci + cc
                if 0 <= nx < w:
                    mask[ny, nx] = True


def _contour_lines_to_polygon(smoothed: np.ndarray, mm_per_px: float) -> Polygon:
    """Convert smoothed binary mask into a valid single Shapely Polygon with holes."""
    h, w = smoothed.shape
    cg = contourpy.contour_generator(z=smoothed)
    raw_lines = cg.lines(0.5)

    rings = []
    for line in raw_lines:
        if len(line) < 4:
            continue
        xs = line[:, 0] * mm_per_px
        ys = (h - 1 - line[:, 1]) * mm_per_px
        coords = list(zip(xs, ys))
        if coords[0] != coords[-1]:
            coords.append(coords[0])
        poly = Polygon(coords).buffer(0)
        if not poly.is_empty and poly.area >= MIN_HOLE_AREA_MM2:
            if isinstance(poly, MultiPolygon):
                for p in poly.geoms:
                    if p.area >= MIN_HOLE_AREA_MM2:
                        rings.append(p)
            else:
                rings.append(poly)

    # Sort descending by area and combine using even-odd XOR (handles nested holes cleanly)
    rings.sort(key=lambda p: p.area, reverse=True)
    combined = Polygon()
    for p in rings:
        combined = combined.symmetric_difference(p)
    combined = combined.buffer(0).simplify(SIMPLIFY_TOL_MM, preserve_topology=True).buffer(0)

    # Keep largest exterior component (drop any residual micro-debris)
    if isinstance(combined, MultiPolygon):
        combined = max(combined.geoms, key=lambda g: g.area)

    # Strip unprintable micro-holes
    valid_holes = [h_ring for h_ring in combined.interiors if Polygon(h_ring).area >= MIN_HOLE_AREA_MM2]
    cleaned = Polygon(combined.exterior, valid_holes).buffer(0)
    assert isinstance(cleaned, Polygon) and cleaned.is_valid and not cleaned.is_empty
    return cleaned


def extract_car_polygon(png_path: Path) -> Polygon:
    """Load stencil PNG, remove non-structural dots, thicken, bridge all islands, vectorize."""
    arr = np.array(Image.open(png_path).convert("L"))
    raw = arr < THRESHOLD
    ys, xs = np.where(raw)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    crop = raw[y0 : y1 + 1, x0 : x1 + 1]
    h, w = crop.shape
    mm_per_px = CAR_WIDTH_MM / w

    def mm_to_rc(x_mm: float, y_mm: float) -> tuple[int, int]:
        return int(round((h - 1) - y_mm / mm_per_px)), int(round(x_mm / mm_per_px))

    # Drop tiny floating non-structural islands (parking sensor dot, 1 px specks, loose dash)
    labeled, num = ndimage.label(crop, structure=np.ones((3, 3)))
    clean = np.zeros_like(crop, dtype=bool)
    for idx in range(1, num + 1):
        comp_mask = labeled == idx
        cy, cx = np.where(comp_mask)
        area_mm2 = len(cx) * (mm_per_px ** 2)
        bx0, bx1 = cx.min() * mm_per_px, cx.max() * mm_per_px
        by0, by1 = (h - 1 - cy.max()) * mm_per_px, (h - 1 - cy.min()) * mm_per_px
        # Drop parking sensor dot below headlight (X ~ 128..133, Y ~ 27..31) & stray specks
        if area_mm2 < 1.5:
            continue
        if 125.0 <= bx0 and bx1 <= 136.0 and 25.0 <= by0 and by1 <= 33.0 and area_mm2 < 8.0:
            continue
        # Drop loose floating mid-bumper crease dash (X ~ 104..136, Y ~ 25..28.5, small height)
        if 102.0 <= bx0 and bx1 <= 138.0 and (by1 - by0) < 4.0 and area_mm2 < 16.0:
            continue
        clean |= comp_mask

    # Thicken thin lines for clean 0.4 mm nozzle printing
    thick = ndimage.binary_dilation(clean, structure=_disk_kernel(DILATE_RADIUS_PX))

    # Add intentional symmetric radial bridges for the front-left and rear-left wheel rims
    bridge_r = max(2, int(round(0.65 / mm_per_px)))  # ~1.3 mm wide discreet bridge
    for cx_mm, cy_mm, rx_mm, ry_mm in [
        (77.5, 24.0, 10.6, 20.0),  # Front-left wheel (stays inside outer tire ring)
        (9.2, 35.8, 6.2, 15.0),    # Rear-left wheel
    ]:
        _draw_thick_segment(thick, mm_to_rc(cx_mm, cy_mm + ry_mm), mm_to_rc(cx_mm, cy_mm - ry_mm), bridge_r)
        _draw_thick_segment(thick, mm_to_rc(cx_mm - rx_mm, cy_mm), mm_to_rc(cx_mm + rx_mm, cy_mm), bridge_r)

    # Connect any remaining interior components cleanly to the main car silhouette via shortest bridge
    for _ in range(30):
        labeled, num = ndimage.label(thick, structure=np.ones((3, 3)))
        if num <= 1:
            break
        sizes = [(np.sum(labeled == i), i) for i in range(1, num + 1)]
        sizes.sort(reverse=True)
        main_id = sizes[0][1]
        main_pts = np.argwhere(labeled == main_id)
        tree = cKDTree(main_pts)
        # Bridge the next largest disconnected component to main_id
        for _, cid in sizes[1:]:
            c_pts = np.argwhere(labeled == cid)
            dists, idxs = tree.query(c_pts, k=1)
            best = int(np.argmin(dists))
            p_comp = tuple(int(v) for v in c_pts[best])
            p_main = tuple(int(v) for v in main_pts[idxs[best]])
            _draw_thick_segment(thick, p_comp, p_main, bridge_r)

    # Verify single connected silhouette
    labeled, num = ndimage.label(thick, structure=np.ones((3, 3)))
    assert num == 1, f"Expected 1 connected car component after bridging, got {num}"

    # Pad mask by 6 px so outer boundary contours always close cleanly
    padded = np.pad(thick.astype(float), pad_width=6, mode="constant", constant_values=0.0)
    smoothed = ndimage.gaussian_filter(padded, sigma=GAUSS_SIGMA)
    poly = _contour_lines_to_polygon(smoothed, mm_per_px)
    # Shift back for 6 px padding on both X and Y so tire bottom lands at Y = 0
    poly = translate(poly, xoff=-6 * mm_per_px, yoff=-6 * mm_per_px)
    return poly


def build_underline_and_tie() -> Polygon:
    """Horizontal bar below front wheels anchored into both front-left and front-right tires."""
    bar = box(BAR_X0, BAR_Y0, BAR_X1, BAR_Y1).buffer(0.9, join_style=1).buffer(-0.9, join_style=1)
    # Rounded endcaps
    bar = box(BAR_X0 + 1.0, BAR_Y0 + 1.0, BAR_X1 - 1.0, BAR_Y1 - 1.0).buffer(1.0, join_style=1)
    # Anchor strut rising into front-right tire bottom (min_Y ≈ 6.56 mm)
    tie = LineString([(BAR_RIGHT_TIE_X, BAR_Y0 + 1.0), (BAR_RIGHT_TIE_X, BAR_RIGHT_TIE_Y_TOP)]).buffer(
        BAR_RIGHT_TIE_W / 2.0, cap_style=2
    )
    # Slight reinforcement into front-left tire bottom
    left_tie = LineString([(82.5, BAR_Y0 + 1.0), (82.5, 2.6)]).buffer(2.6, cap_style=2)
    return unary_union([bar, tie, left_tie]).buffer(0)


def build_audi_rings() -> Polygon:
    """4 crisp interlocking white Audi rings scaled & tilted to match the C7 grille."""
    rings = []
    for i in range(4):
        cx = (i - 1.5) * RING_SPACING
        outer = Polygon([(cx + RING_R_OUT * np.cos(t), RING_R_OUT * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)])
        inner = Polygon([(cx + RING_R_IN * np.cos(t), RING_R_IN * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)])
        rings.append(outer.difference(inner))
    u = unary_union(rings)
    u = scale(u, xfact=RING_X_SCALE, yfact=1.0, origin=(0, 0))
    u = rotate(u, angle=RING_ANGLE_DEG, origin=(0, 0))
    u = translate(u, xoff=RINGS_CENTER[0], yoff=RINGS_CENTER[1])
    return u.buffer(0)


def build_s7_badge() -> tuple[Polygon, Polygon, Polygon]:
    """Return (badge_frame_black_2d, red_2d, white_s7_2d) connected up to the underline bar."""
    ox, oy = BADGE_ORIGIN_X, BADGE_BASE_Y

    # Red Audi Sport slanted parallelogram
    red_rhombus = Polygon([
        (ox, oy),
        (ox + RHOMBUS_W, oy),
        (ox + RHOMBUS_W + RHOMBUS_SLANT, oy + RHOMBUS_H),
        (ox + RHOMBUS_SLANT, oy + RHOMBUS_H),
    ])

    # Sporty geometric 'S' overlapping right edge of the red rhombus (matching reference emblem)
    s_line = LineString([
        (13.0, 8.2),
        (3.8, 8.2),
        (2.4, 5.4),
        (12.0, 5.0),
        (10.6, 1.8),
        (0.8, 1.8),
    ])
    s_raw = s_line.buffer(1.24, join_style=1, cap_style=2)
    s_raw = skew(s_raw, xs=14.0, ys=0.0, origin=(6.5, 5.0))
    white_s = translate(s_raw, xoff=ox + 8.8, yoff=oy + 2.4)

    # Sporty geometric '7' tightly kerned to the right of 'S'
    seven_line = LineString([
        (0.4, 8.2),
        (11.4, 8.2),
        (3.6, 1.8),
    ])
    seven_raw = seven_line.buffer(1.24, join_style=1, cap_style=2)
    seven_raw = skew(seven_raw, xs=10.0, ys=0.0, origin=(6.0, 5.0))
    white_7 = translate(seven_raw, xoff=ox + 24.8, yoff=oy + 2.4)

    white_s7 = unary_union([white_s, white_7]).buffer(0)

    # Black outline frame surrounding entire emblem fused cleanly into the underline bar
    emblem_union = unary_union([red_rhombus, white_s7])
    frame = emblem_union.buffer(BADGE_FRAME_PAD, join_style=1)

    # Solid wide black backing band fusing the whole top edge of the S7 badge seamlessly to underline bar
    conn_left = box(ox + RHOMBUS_SLANT - 1.2, oy + RHOMBUS_H - 1.2, ox + RHOMBUS_SLANT + RHOMBUS_W + 1.2, BAR_Y0 + 1.5)
    conn_right = box(ox + 24.2, oy + 9.2, ox + 36.8, BAR_Y0 + 1.5)
    badge_black = unary_union([frame, conn_left, conn_right]).buffer(0)

    # Crisp black separation border between red parallelogram and overlapping white 'S'
    red_cut = red_rhombus.difference(white_s.buffer(BADGE_OUTLINE_GAP)).buffer(0)
    return badge_black, red_cut, white_s7


def _poly_to_faces(geom) -> list[Face]:
    """Convert Shapely Polygon / MultiPolygon into Build123d Face objects."""
    polys = [geom] if isinstance(geom, Polygon) else list(geom.geoms) if isinstance(geom, MultiPolygon) else []
    faces: list[Face] = []
    for poly in polys:
        poly = poly.buffer(0)
        if poly.is_empty or poly.area < 0.05:
            continue
        sub = [poly] if isinstance(poly, Polygon) else list(poly.geoms)
        for sp in sub:
            ext_coords = list(sp.exterior.coords)[:-1]
            if len(ext_coords) < 3:
                continue
            outer_wire = Wire.make_polygon([(float(x), float(y), 0.0) for x, y in ext_coords], close=True)
            inner_wires = []
            for hole in sp.interiors:
                h_coords = list(hole.coords)[:-1]
                if len(h_coords) >= 3:
                    inner_wires.append(Wire.make_polygon([(float(x), float(y), 0.0) for x, y in h_coords], close=True))
            try:
                f = Face(outer_wire, inner_wires)
                if f.is_valid:
                    faces.append(f)
            except Exception:
                # Fallback: sanitize with tiny positive/negative buffer
                pass
    return faces


def _extrude_aligned(face: Face, z_start: float, height: float) -> Solid:
    """Extrude a planar Face and align its Z span strictly to [z_start, z_start + height]."""
    s = extrude(face, amount=height, dir=(0.0, 0.0, 1.0))
    z_min = s.bounding_box().min.Z
    return s.translate((0.0, 0.0, z_start - z_min))


def _extrude_shapely(geom, z_start: float, height: float, label: str, color: Color) -> Compound:
    faces = _poly_to_faces(geom)
    solids = []
    for f in faces:
        s = _extrude_aligned(f, z_start, height)
        solids.extend(s.solids())
    comp = Compound(label=label, children=solids)
    comp.color = color
    return comp


def save_2d_preview(black_2d, red_2d, white_2d, out_path: Path) -> None:
    """Save a crisp 3-color 2D vector layout plot for visual verification."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MplPath

    def _plot_geom(ax, geom, facecolor):
        polys = [geom] if isinstance(geom, Polygon) else list(geom.geoms) if isinstance(geom, MultiPolygon) else []
        for p in polys:
            verts = []
            codes = []
            ext = np.asarray(p.exterior.coords)
            verts.extend(ext)
            codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(ext) - 2) + [MplPath.CLOSEPOLY])
            for hole in p.interiors:
                hc = np.asarray(hole.coords)
                verts.extend(hc)
                codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(hc) - 2) + [MplPath.CLOSEPOLY])
            patch = PathPatch(MplPath(verts, codes), facecolor=facecolor, edgecolor="none", antialiased=True)
            ax.add_patch(patch)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    minx, miny, maxx, maxy = black_2d.bounds
    pad = 8.0
    fig, ax = plt.subplots(figsize=(11, 6.8), dpi=180)
    fig.patch.set_facecolor("#ECEEF1")
    ax.set_facecolor("#ECEEF1")
    _plot_geom(ax, black_2d, "#1A1C1E")
    _plot_geom(ax, red_2d, "#D6181F")
    _plot_geom(ax, white_2d, "#FFFFFF")
    ax.set_xlim(minx - pad, maxx + pad)
    ax.set_ylim(miny - pad, maxy + pad)
    ax.set_aspect("equal")
    ax.grid(True, color="#B0B7C0", alpha=0.25, linewidth=0.5)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.set_title("Audi A7 / S7 — 3-Color Wall Silhouette Layout (200 mm width)")
    plt.tight_layout()
    plt.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)


def build_2d_layers():
    """Construct all 2D shapely layers and verify single-piece connectivity."""
    car_poly = extract_car_polygon(STENCIL_PATH)
    bar_poly = build_underline_and_tie()
    white_rings = build_audi_rings()
    badge_black, red_2d, white_s7 = build_s7_badge()

    # Solid black backing halo under white Audi rings so they fuse cleanly to grille slats
    rings_backing = white_rings.buffer(RING_BACKING_BUF, join_style=1)

    black_full = unary_union([car_poly, bar_poly, badge_black, rings_backing]).buffer(0)
    assert isinstance(black_full, Polygon), f"black_full must be a single Polygon, got {type(black_full)}"

    white_2d = unary_union([white_rings, white_s7]).buffer(0)
    # Subtract color inlays cleanly from the top 0.80 mm of black for zero-overlap multi-color slicing
    black_top = black_full.difference(red_2d.buffer(0.01)).difference(white_2d.buffer(0.01)).buffer(0)
    return black_full, black_top, red_2d, white_2d


def build_parts(layers=None) -> tuple[Compound, Compound, Compound, Compound]:
    """Build (assembled_compound, black_comp, red_comp, white_comp) as fresh unparented objects."""
    black_full, black_top, red_2d, white_2d = layers if layers is not None else build_2d_layers()

    # Black base (0..2.20 mm) + Black top (2.20..3.00 mm), strictly Z-aligned
    black_base_solids = [_extrude_aligned(f, 0.0, BASE_Z) for f in _poly_to_faces(black_full)]
    black_top_solids = [_extrude_aligned(f, BASE_Z, INLAY_Z) for f in _poly_to_faces(black_top)]

    all_black = []
    for s in black_base_solids:
        all_black.extend(s.solids())
    for s in black_top_solids:
        all_black.extend(s.solids())
    black_comp = Compound(label="body_black", children=all_black)
    black_comp.color = COLOR_BLACK

    red_comp = _extrude_shapely(red_2d, BASE_Z, INLAY_Z, label="accent_red", color=COLOR_RED)
    white_comp = _extrude_shapely(white_2d, BASE_Z, INLAY_Z, label="accent_white", color=COLOR_WHITE)

    # Fresh assembly referencing unparented solid wrappers for reliable STEP export
    b_asm = Compound(label="body_black", children=[Solid(s.wrapped) for s in black_comp.solids()])
    b_asm.color = COLOR_BLACK
    r_asm = Compound(label="accent_red", children=[Solid(s.wrapped) for s in red_comp.solids()])
    r_asm.color = COLOR_RED
    w_asm = Compound(label="accent_white", children=[Solid(s.wrapped) for s in white_comp.solids()])
    w_asm.color = COLOR_WHITE

    asm = Compound(label="audi-a7-s7-silhouette", children=[b_asm, r_asm, w_asm])
    validate_x2d_bounds(asm, dual=True)
    return asm, black_comp, red_comp, white_comp


# Save 2D check plot & build module-level `part` for MCP inspection
_layers = build_2d_layers()
save_2d_preview(_layers[0], _layers[2], _layers[3], SCRATCH_2D_PNG)
part, _black_c, _red_c, _white_c = build_parts(_layers)


if __name__ == "__main__" and Path(sys.argv[0]).resolve() == Path(__file__).resolve():
    exports_dir = Path(__file__).resolve().parent.parent / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    slug = "audi-a7-s7-silhouette"

    # Fresh unparented instances for reliable build123d 0.12.0 export_step
    asm_f, black_f, red_f, white_f = build_parts(_layers)
    export_step(asm_f, str(exports_dir / f"{slug}.step"))
    export_stl(asm_f, str(exports_dir / f"{slug}.stl"))
    export_stl(black_f, str(exports_dir / f"{slug}-black.stl"))
    export_stl(red_f, str(exports_dir / f"{slug}-red.stl"))
    export_stl(white_f, str(exports_dir / f"{slug}-white.stl"))

    bb = asm_f.bounding_box().size
    print(f"Exported {slug}.step/.stl + per-color STLs ({bb.X:.2f} x {bb.Y:.2f} x {bb.Z:.2f} mm)")
    print(f"Solids: black={len(black_f.solids())}, red={len(red_f.solids())}, white={len(white_f.solids())}")
