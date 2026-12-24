# Verified `Build123d 0.12.0` + `OCP 7.9.3` & Bambu Studio X2D Patterns

Copy-pasteable patterns verified directly in this repository. Every snippet avoids a real bug encountered on Windows with `build123d==0.12.0` and `cadquery-ocp==7.9.3.1.1`.

---

## 1. Empty 300-Byte `.step` / `RuntimeError: Failed to write STEP file`

Two `build123d 0.12.0` quirks trigger empty STEP headers or `IFSelect_RetVoid`:
1. Passing a `Part` wrapping a single-solid `TopoDS_Compound` directly into `export_step`.
2. Passing a shape whose `.parent` was mutated by `Compound(children=[b, lid])`.

**Fix:** Always unwrap single solids at the end of `build_*()` AND pass **fresh** `build_*()` instances into `export_step`:

```python
solids = bp.part.solids()
result = solids[0] if len(solids) == 1 else bp.part
result.label = "my-part"
return result
```

```python
# In __main__: call fresh constructors (parent is None!)
targets = [
    (f"{slug}-base", build_base()),
    (f"{slug}-lid", build_lid()),
    (slug, build_assembled()),
]
for name, shape in targets:
    export_step(shape, str(exports_dir / f"{name}.step"))
    export_stl(shape, str(exports_dir / f"{name}.stl"))
```

---

## 2. MCP `exec()` vs CLI `__main__` Collision Guard

`cadquery_or_build123d_execute(script_path=...)` runs scripts via `exec()` with `__name__ == "__main__"`. Without this guard, MCP inspection re-exports files into `exports/` and collides with CLI runs:

```python
if __name__ == "__main__" and Path(sys.argv[0]).resolve() == Path(__file__).resolve():
    exports_dir = Path(__file__).resolve().parent.parent / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(__file__).stem
    fresh_part = build_model()
    export_step(fresh_part, str(exports_dir / f"{stem}.step"))
    export_stl(fresh_part, str(exports_dir / f"{stem}.stl"))
```

---

## 3. `SlotCenterToCenter` Orientation (Default Is Horizontal!)

`SlotCenterToCenter(center_separation, height)` defaults to **`rotation=0` (elongated along X)**.  
For vertical leveling slots (elongated along Y), **always pass `rotation=90`**:

```python
# Vertical slot: 3.60 mm wide (X) x 14.00 mm tall (Y)
SLOT_WIDTH = 3.60
SLOT_LENGTH_Y = 14.00
SLOT_SEP_Y = SLOT_LENGTH_Y - SLOT_WIDTH  # 10.40

with Locations((sx, 0.0)):
    SlotCenterToCenter(SLOT_SEP_Y, SLOT_WIDTH, rotation=90)
```

---

## 4. Untwisted `45°` `loft()` Bosses & Recessed Pockets

Isolate each `loft()` inside its own `with BuildPart(mode=...):` block inside the loop so `pending_faces` only holds the 2 matching sketches for that single side. Extend subtraction lofts **`-0.20 mm` below `Z = 0`** to prevent coplanar boolean slivers:

```python
# Rear embossed 45° boss (Z = PLATE_THICK .. TOTAL_HEIGHT)
for sx in (-half_pitch, half_pitch):
    with BuildPart(mode=Mode.ADD):
        with BuildSketch(Plane.XY.offset(PLATE_THICK)):
            with Locations((sx, 0.0)):
                SlotCenterToCenter(SLOT_SEP_Y, REAR_BOSS_BASE_W, rotation=90)
        with BuildSketch(Plane.XY.offset(TOTAL_HEIGHT)):
            with Locations((sx, 0.0)):
                SlotCenterToCenter(SLOT_SEP_Y, REAR_BOSS_TOP_W, rotation=90)
        loft()

# Front 45° recessed pocket (starts at Z = -0.20, seats flat at Z = POCKET_DEPTH)
for sx in (-half_pitch, half_pitch):
    with BuildPart(mode=Mode.SUBTRACT):
        with BuildSketch(Plane.XY.offset(-0.20)):
            with Locations((sx, 0.0)):
                SlotCenterToCenter(SLOT_SEP_Y, POCKET_START_W, rotation=90)
        with BuildSketch(Plane.XY.offset(POCKET_DEPTH)):
            with Locations((sx, 0.0)):
                SlotCenterToCenter(SLOT_SEP_Y, POCKET_SEAT_W, rotation=90)
        loft()
```

---

## 5. Stable `Z = 0` Bed Chamfer Ordering

Apply the outer perimeter `45°` bed chamfer **immediately after** extruding the base block and **before** cutting any `Z = 0` pockets or slots:

```python
with BuildSketch(Plane.XY):
    RectangleRounded(PLATE_SIZE, PLATE_SIZE, radius=CORNER_R)
extrude(amount=PLATE_THICK)

bottom_edges = bp.faces().sort_by(Axis.Z)[0].edges()
chamfer(bottom_edges, length=FRONT_CHAMFER)  # Keep < 0.5 * min_edge_length
```

---

## 6. Two-Part Flipped Lid Coordinate Mapping & Zero-Creep Snap Fits

When a lid is printed front-face-down at `Z = 0` and flipped onto a base of height `TOTAL_DEPTH`:

```python
lid_mounted = Pos(0.0, 0.0, TOTAL_DEPTH) * Rot(180.0, 0.0, 0.0) * lid_print
```

This maps `(x, y_print, z_print) -> (x, -y_print, TOTAL_DEPTH - z_print)`:
- Features placed at **`+Y`** on `lid_print` (e.g. screwdriver pry notches) end up on the **`-Y` bottom (floor-facing)** edge on the wall.
- Design `45°` snap-fit beads inside matching `45°` detent grooves with `0.30–0.40 mm` resting clearance (`0.0 mm³` interference in `gemcad_check_step`) so tabs flex only during assembly and do not creep in PLA.

---

## 7. Bambu Studio X2D + AMS 2 Pro Slicing Quick Reference

- **Orange-red fields + `↺` icon:** Simply indicates values modified from the factory preset (`0.20mm Standard @BBL X2D`), **not an error**.
- **Shallow flat recesses/pockets (e.g. `1.6 mm` screw-head pockets):** Use `Support` → `Type: normal(auto)` + **`On build plate only`** (avoid `tree(auto)` for low horizontal pockets).
- **Single-nozzle AMS setup (`Auxiliary Nozzle: AMS Not installed`):** Keep `Support/raft base` and `Support/raft interface` set to **`Default`** — do **not** mix PLA and PETG inside one nozzle (causes weak layer delamination). Only use PLA↔PETG `Z distance = 0 mm` when two separate nozzles are loaded.
- **Thin plates (`~1.8–3.0 mm`):** Default `4` bottom + `5` top shells (`0.8 + 1.0 = 1.8 mm`) already print a `1.8 mm` plate completely solid; setting `Wall loops: 4` reinforces screw slots without needing `100%` sparse infill.
