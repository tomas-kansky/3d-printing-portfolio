"""Silueta Audi A7 na tričko — čistá, protažená (1.20x), 0.60 mm (2 barvy) + SVG/PNG.

Category: art-and-gifts
Purpose: Clean, sporty elongated (1.20x horizontal stretch, 225 mm wide) Audi A7 C7
         Sportback silhouette without underline bar or S7 badge, optimized for
         light/white T-shirts:
           - Full-depth 2-color 0.60 mm (3 layers @ 0.20 mm) STEP/STL for Bambu Lab X2D
             (fits both single-nozzle 256x256 and dual-nozzle 235.5x256 plates!)
           - Pure-vector SVG (evenodd, mm units) for HTV vinyl plotters / DTF print shops
           - Exact 300 DPI transparent RGBA PNG for iron-on transfer paper / DTF
Source: Clean anonymized monochrome stencil `src/audi-a7-stencil.png` (no license plate).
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
from shapely.geometry import MultiPolygon, Polygon
from shapely.affinity import rotate, scale, translate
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

# --- Global elongated dimensions (mm) ---
CAR_WIDTH_MM = 225.0       # True-to-life chest size; fits even dual-nozzle X2D (235.5 mm)
HORIZONTAL_STRETCH = 1.20  # Recommended 1.20x elongation -> sleek low A7 Sportback (~225 x 87.9 mm)
TOTAL_Z = 0.60             # 3 layers @ 0.20 mm — ultra-thin full-depth flush 2-color print

# --- Stencil conditioning ---
THRESHOLD = 160
DILATE_RADIUS_PX = 1       # Keep crisp open spokes & grille slats
GAUSS_SIGMA = 0.65
SIMPLIFY_TOL_MM = 0.24
MIN_HOLE_AREA_MM2 = 1.0

# Scale factors relative to the original 200 mm un-stretched layout
_SX = CAR_WIDTH_MM / 200.0            # 1.1250
_SY = _SX / HORIZONTAL_STRETCH        # 0.9375

# --- 4 crisp circular white Audi rings on solid black backing (UN-STRETCHED!) ---
RINGS_CENTER = (164.5 * _SX, 40.3 * _SY)  # (185.06, 37.78)
RING_R_OUT = 2.95
RING_R_IN = 1.85           # 1.10 mm crisp stroke
RING_SPACING = 4.05
RING_X_SCALE = 0.95        # Keep rings near-circular (only subtle grille perspective)
RING_ANGLE_DEG = 1.5
RING_BACKING_BUF = 0.95    # Solid black halo so white rings pop cleanly on a WHITE T-shirt

# --- Filament / transfer colors ---
HEX_BLACK = "#1A1C1E"
HEX_WHITE = "#FFFFFF"
COLOR_BLACK = Color(0.10, 0.11, 0.12)
COLOR_WHITE = Color(0.97, 0.97, 0.97)

STENCIL_PATH = Path(__file__).resolve().parent / "audi-a7-stencil.png"
PREVIEW_PNG = Path(__file__).resolve().parent.parent / "assets" / "preview.png"


def _disk_kernel(radius: int) -> np.ndarray:
    y, x = np.ogrid[-radius : radius + 1, -radius : radius + 1]
    return (x * x + y * y) <= (radius * radius)


def _draw_thick_segment(mask: np.ndarray, p0: tuple[int, int], p1: tuple[int, int], radius_px: int) -> None:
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


def _contour_lines_to_polygon(smoothed: np.ndarray, mm_per_px_x: float, mm_per_px_y: float) -> Polygon:
    h, _ = smoothed.shape
    cg = contourpy.contour_generator(z=smoothed)
    raw_lines = cg.lines(0.5)

    rings = []
    for line in raw_lines:
        if len(line) < 4:
            continue
        xs = line[:, 0] * mm_per_px_x
        ys = (h - 1 - line[:, 1]) * mm_per_px_y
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

    rings.sort(key=lambda p: p.area, reverse=True)
    combined = Polygon()
    for p in rings:
        combined = combined.symmetric_difference(p)
    combined = combined.buffer(0).simplify(SIMPLIFY_TOL_MM, preserve_topology=True).buffer(0)

    if isinstance(combined, MultiPolygon):
        combined = max(combined.geoms, key=lambda g: g.area)

    valid_holes = [h_ring for h_ring in combined.interiors if Polygon(h_ring).area >= MIN_HOLE_AREA_MM2]
    cleaned = Polygon(combined.exterior, valid_holes).buffer(0)
    assert isinstance(cleaned, Polygon) and cleaned.is_valid and not cleaned.is_empty
    return cleaned


def extract_stretched_car_polygon(png_path: Path) -> Polygon:
    """Load stencil, clean specks, thicken, bridge all islands, vectorize with 1.20x X stretch."""
    arr = np.array(Image.open(png_path).convert("L"))
    raw = arr < THRESHOLD
    ys, xs = np.where(raw)
    crop = raw[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    h, w = crop.shape
    mm_per_px_x = CAR_WIDTH_MM / w
    mm_per_px_y = mm_per_px_x / HORIZONTAL_STRETCH
    area_per_px = mm_per_px_x * mm_per_px_y

    def mm_to_rc(x_mm: float, y_mm: float) -> tuple[int, int]:
        return int(round((h - 1) - y_mm / mm_per_px_y)), int(round(x_mm / mm_per_px_x))

    # Drop tiny non-structural specks, parking sensor dot, and loose bumper dash
    labeled, num = ndimage.label(crop, structure=np.ones((3, 3)))
    clean = np.zeros_like(crop, dtype=bool)
    for idx in range(1, num + 1):
        comp_mask = labeled == idx
        cy, cx = np.where(comp_mask)
        area_mm2 = len(cx) * area_per_px
        bx0_orig = cx.min() * (200.0 / w)
        bx1_orig = cx.max() * (200.0 / w)
        by0_orig = (h - 1 - cy.max()) * (200.0 / w)
        by1_orig = (h - 1 - cy.min()) * (200.0 / w)
        if area_mm2 < 1.8:
            continue
        if 125.0 <= bx0_orig and bx1_orig <= 136.0 and 25.0 <= by0_orig and by1_orig <= 33.0 and area_mm2 < 10.0:
            continue
        if 102.0 <= bx0_orig and bx1_orig <= 138.0 and (by1_orig - by0_orig) < 4.0 and area_mm2 < 20.0:
            continue
        clean |= comp_mask

    thick = ndimage.binary_dilation(clean, structure=_disk_kernel(DILATE_RADIUS_PX))

    # Symmetric radial wheel bridges (computed in stretched coordinates)
    bridge_r = max(2, int(round(0.65 / mm_per_px_x)))
    for cx_mm, cy_mm, rx_mm, ry_mm in [
        (77.5 * _SX, 24.0 * _SY, 10.6 * _SX, 20.0 * _SY),  # Front-left wheel
        (9.2 * _SX, 35.8 * _SY, 6.2 * _SX, 15.0 * _SY),    # Rear-left wheel
    ]:
        _draw_thick_segment(thick, mm_to_rc(cx_mm, cy_mm + ry_mm), mm_to_rc(cx_mm, cy_mm - ry_mm), bridge_r)
        _draw_thick_segment(thick, mm_to_rc(cx_mm - rx_mm, cy_mm), mm_to_rc(cx_mm + rx_mm, cy_mm), bridge_r)

    # Auto-bridge any remaining interior components to main car body
    for _ in range(30):
        labeled, num = ndimage.label(thick, structure=np.ones((3, 3)))
        if num <= 1:
            break
        sizes = sorted([(np.sum(labeled == i), i) for i in range(1, num + 1)], reverse=True)
        main_id = sizes[0][1]
        main_pts = np.argwhere(labeled == main_id)
        tree = cKDTree(main_pts)
        for _, cid in sizes[1:]:
            c_pts = np.argwhere(labeled == cid)
            dists, idxs = tree.query(c_pts, k=1)
            best = int(np.argmin(dists))
            _draw_thick_segment(
                thick,
                tuple(int(v) for v in c_pts[best]),
                tuple(int(v) for v in main_pts[idxs[best]]),
                bridge_r,
            )

    _, num = ndimage.label(thick, structure=np.ones((3, 3)))
    assert num == 1, f"Expected 1 connected car component, got {num}"

    padded = np.pad(thick.astype(float), pad_width=6, mode="constant", constant_values=0.0)
    smoothed = ndimage.gaussian_filter(padded, sigma=GAUSS_SIGMA)
    poly = _contour_lines_to_polygon(smoothed, mm_per_px_x, mm_per_px_y)
    poly = translate(poly, xoff=-6 * mm_per_px_x, yoff=-6 * mm_per_px_y)
    return poly


def build_audi_rings() -> Polygon:
    """4 crisp un-stretched interlocking white Audi rings centered on the grille."""
    rings = []
    for i in range(4):
        cx = (i - 1.5) * RING_SPACING
        outer = Polygon([(cx + RING_R_OUT * np.cos(t), RING_R_OUT * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 56, endpoint=False)])
        inner = Polygon([(cx + RING_R_IN * np.cos(t), RING_R_IN * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 56, endpoint=False)])
        rings.append(outer.difference(inner))
    u = unary_union(rings)
    u = scale(u, xfact=RING_X_SCALE, yfact=1.0, origin=(0, 0))
    u = rotate(u, angle=RING_ANGLE_DEG, origin=(0, 0))
    u = translate(u, xoff=RINGS_CENTER[0], yoff=RINGS_CENTER[1])
    return u.buffer(0)


def _poly_to_faces(geom) -> list[Face]:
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
                pass
    return faces


def _extrude_aligned(face: Face, z_start: float, height: float) -> Solid:
    s = extrude(face, amount=height, dir=(0.0, 0.0, 1.0))
    return s.translate((0.0, 0.0, z_start - s.bounding_box().min.Z))


def _extrude_shapely(geom, z_start: float, height: float, label: str, color: Color) -> Compound:
    solids = []
    for f in _poly_to_faces(geom):
        solids.extend(_extrude_aligned(f, z_start, height).solids())
    comp = Compound(label=label, children=solids)
    comp.color = color
    return comp


def build_2d_layers():
    car_poly = extract_stretched_car_polygon(STENCIL_PATH)
    white_rings = build_audi_rings()

    # Solid black capsule behind the 4 white rings so they pop cleanly on a white T-shirt
    rings_backing = white_rings.buffer(RING_BACKING_BUF, join_style=1)
    rings_capsule = white_rings.convex_hull.intersection(rings_backing.convex_hull).buffer(0.35)

    black_full = unary_union([car_poly, rings_backing, rings_capsule]).buffer(0)
    assert isinstance(black_full, Polygon), f"Expected 1 connected black polygon, got {type(black_full)}"

    # Full-depth flush separation (Z = 0.00..0.60 mm) — zero overlap between black and white!
    black_2d = black_full.difference(white_rings.buffer(0.01)).buffer(0)
    return black_2d, white_rings, black_full


def _geom_to_svg_path(geom, minx: float, maxy: float) -> str:
    polys = [geom] if isinstance(geom, Polygon) else list(geom.geoms) if isinstance(geom, MultiPolygon) else []
    cmds = []
    for p in polys:
        ext = list(p.exterior.coords)
        cmds.append("M " + " L ".join(f"{x - minx:.2f},{maxy - y:.2f}" for x, y in ext[:-1]) + " Z")
        for hole in p.interiors:
            hc = list(hole.coords)
            cmds.append("M " + " L ".join(f"{x - minx:.2f},{maxy - y:.2f}" for x, y in hc[:-1]) + " Z")
    return " ".join(cmds)


def export_svg(black_2d, white_2d, bounds: tuple[float, float, float, float], out_path: Path) -> None:
    """Export pure-vector SVG with real mm dimensions & transparent background."""
    minx, miny, maxx, maxy = bounds
    w_mm = maxx - minx
    h_mm = maxy - miny
    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{w_mm:.2f}mm" height="{h_mm:.2f}mm"
     viewBox="0 0 {w_mm:.2f} {h_mm:.2f}">
  <g id="body_black">
    <path fill="{HEX_BLACK}" fill-rule="evenodd" d="{_geom_to_svg_path(black_2d, minx, maxy)}"/>
  </g>
  <g id="accent_white">
    <path fill="{HEX_WHITE}" fill-rule="evenodd" d="{_geom_to_svg_path(white_2d, minx, maxy)}"/>
  </g>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")


def _plot_geom(ax, geom, facecolor: str) -> None:
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MplPath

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
        ax.add_patch(PathPatch(MplPath(verts, codes), facecolor=facecolor, edgecolor="none", antialiased=True))


def export_300dpi_png(black_2d, white_2d, bounds: tuple[float, float, float, float], out_path: Path) -> None:
    """Export exact physical-size 300 DPI transparent RGBA PNG for DTF / transfer paper."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    minx, miny, maxx, maxy = bounds
    w_in = (maxx - minx) / 25.4
    h_in = (maxy - miny) / 25.4
    fig = plt.figure(figsize=(w_in, h_in), dpi=300)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(minx, maxx)
    ax.set_ylim(miny, maxy)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    _plot_geom(ax, black_2d, HEX_BLACK)
    _plot_geom(ax, white_2d, HEX_WHITE)
    fig.savefig(out_path, dpi=300, transparent=True, facecolor="none")
    plt.close(fig)


def export_jpg(png_path: Path, out_path: Path, margin_px: int = 60) -> None:
    """Composite the exact 300 DPI transparent PNG onto a clean white background as high-quality JPG."""
    rgba = Image.open(png_path).convert("RGBA")
    w, h = rgba.size
    canvas = Image.new("RGB", (w + 2 * margin_px, h + 2 * margin_px), (255, 255, 255))
    canvas.paste(rgba, (margin_px, margin_px), mask=rgba.split()[3])
    canvas.save(out_path, format="JPEG", quality=95, subsampling=0, dpi=(300, 300))


def save_preview_png(black_2d, white_2d, bounds: tuple[float, float, float, float], out_path: Path) -> None:
    """Save clean white-shirt mockup preview with mm axes & physical dimensions."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    minx, miny, maxx, maxy = bounds
    pad = 8.0
    w_mm = maxx - minx
    h_mm = maxy - miny
    fig, ax = plt.subplots(figsize=(12, 5.4), dpi=170)
    fig.patch.set_facecolor("#F7F8FA")
    ax.set_facecolor("#FFFFFF")
    _plot_geom(ax, black_2d, HEX_BLACK)
    _plot_geom(ax, white_2d, HEX_WHITE)
    ax.set_xlim(minx - pad, maxx + pad)
    ax.set_ylim(miny - pad, maxy + pad)
    ax.set_aspect("equal")
    ax.grid(True, color="#CFD5DD", alpha=0.35, linewidth=0.5)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.set_title(
        f"Audi A7 — Čistá silueta (1.20×) na bílé tričko ({w_mm:.1f} × {h_mm:.1f} × {TOTAL_Z:.2f} mm · 3 vrstvy)",
        fontsize=11.5,
        fontweight="bold",
        color="#1A1C1E",
        pad=10,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)


def build_parts(layers=None) -> tuple[Compound, Compound, Compound]:
    black_2d, white_2d, _ = layers if layers is not None else build_2d_layers()
    black_comp = _extrude_shapely(black_2d, 0.0, TOTAL_Z, label="body_black", color=COLOR_BLACK)
    white_comp = _extrude_shapely(white_2d, 0.0, TOTAL_Z, label="accent_white", color=COLOR_WHITE)

    b_asm = Compound(label="body_black", children=[Solid(s.wrapped) for s in black_comp.solids()])
    b_asm.color = COLOR_BLACK
    w_asm = Compound(label="accent_white", children=[Solid(s.wrapped) for s in white_comp.solids()])
    w_asm.color = COLOR_WHITE

    asm = Compound(label="audi-a7-tshirt", children=[b_asm, w_asm])
    validate_x2d_bounds(asm, dual=True)  # 225 mm fits even dual-nozzle X2D (235.5x256 mm)
    return asm, black_comp, white_comp


_layers = build_2d_layers()
_bounds = _layers[2].bounds
save_preview_png(_layers[0], _layers[1], _bounds, PREVIEW_PNG)
part, _black_c, _white_c = build_parts(_layers)

if __name__ == "__main__" and Path(sys.argv[0]).resolve() == Path(__file__).resolve():
    exports_dir = Path(__file__).resolve().parent.parent / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    slug = "audi-a7-s7-tshirt"

    b2d, w2d, _ = _layers
    print(f"2D overlap (mm2): b&w={b2d.intersection(w2d).area:.6f}")

    # Export vector SVG + 300 DPI transparent PNG + clean white-background JPG
    export_svg(b2d, w2d, _bounds, exports_dir / f"{slug}.svg")
    png_300_path = exports_dir / f"{slug}-300dpi.png"
    export_300dpi_png(b2d, w2d, _bounds, png_300_path)
    export_jpg(png_300_path, exports_dir / f"{slug}.jpg")

    # Export fresh unparented 3D solids for reliable build123d 0.12.0 STEP output
    asm_f, black_f, white_f = build_parts(_layers)
    export_step(asm_f, str(exports_dir / f"{slug}.step"))
    export_stl(asm_f, str(exports_dir / f"{slug}.stl"))
    export_stl(black_f, str(exports_dir / f"{slug}-black.stl"))
    export_stl(white_f, str(exports_dir / f"{slug}-white.stl"))

    bb = asm_f.bounding_box().size
    print(f"Exported {slug} STEP/STL/SVG/300dpi-PNG ({bb.X:.2f} x {bb.Y:.2f} x {bb.Z:.2f} mm)")
    print(f"Solids: black={len(black_f.solids())}, white={len(white_f.solids())}")
