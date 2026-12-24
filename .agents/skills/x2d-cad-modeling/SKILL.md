---
name: x2d-cad-modeling
description: >-
  Step-by-step Build123d CAD modeling, DFM verification, STEP/STL export, and
  Bambu Studio X2D print-prep runbook for 3d-printing-portfolio. Activate
  whenever creating, modifying, exporting, or verifying any 3D-printable model
  in this repository.
---

# X2D CAD Modeling Runbook (`Build123d` + Bambu Lab X2D)

Follow these 7 steps in exact order for every new or modified 3D model in `3d-printing-portfolio`.

## Step 1: Read Context & Confirm Missing Dimensions

1. Read only what you need from:
   - [docs/PRINTER_X2D.md](../../../docs/PRINTER_X2D.md) (build volumes, AMS 2 Pro, dual-nozzle notes)
   - [docs/DESIGN_GUIDELINES.md](../../../docs/DESIGN_GUIDELINES.md) (clearances, M2–M5 holes, walls, bed chamfer)
2. If the user attached caliper or wall-mount photos:
   - Compute symmetric hole geometry from outer span ($D_{\text{out}}$) and inner span ($D_{\text{in}}$):
     - Center-to-center pitch: $(D_{\text{out}} + D_{\text{in}}) / 2$
     - Nominal hole width: $(D_{\text{out}} - D_{\text{in}}) / 2$ (add `+0.10` to `+0.15 mm` FDM internal-hole compensation)
   - Check if the wall box/screws sit crooked — use plain oblong leveling slots instead of tight round holes.
3. If any critical functional dimension, mounting method, or clearance is unknown, ask the user via `ask_question` before writing CAD code.

## Step 2: Scaffold Inside `models/<category>/<model-slug>/`

- Allowed categories: `home-and-living`, `tech-and-desk`, `workshop-and-organization`, `printer-upgrades`, `mechanical-parts`, `art-and-gifts`, `calibration`.
- Run:
  ```powershell
  .\scripts\new-model.ps1 -Category <category> -Slug <kebab-case-slug> -Title "<Czech Title>"
  ```
- Never drop loose `.py`, `.step`, or `.stl` files into `models/` or category roots.

## Step 3: Model in Print Orientation (`Z = 0` on Textured PEI)

Read [references/build123d-patterns.md](./references/build123d-patterns.md) before writing `src/<slug>.py` to avoid `Build123d 0.12.0` / `OCP 7.9.3` gotchas.

Mandatory checks while writing `src/<slug>.py`:
- Keep all dimensions as named `UPPER_SNAKE_CASE` constants (mm) at the top of the file.
- Import constants/helpers from `shared/python/` (`x2d_constants.py`, `primitives.py`).
- Orient the part ready to print flat at **`Z = 0`** (cosmetic/gluing flat face on Textured PEI bed).
- Keep Z steps and floor thicknesses as multiples of **`0.20 mm`** (minimum clamping floor under screw heads **`>= 1.40 mm`**).
- Apply `0.5–0.8 mm × 45°` bottom perimeter chamfer **right after** the initial base extrusion (before cutting `Z = 0` pockets).
- Validate bounding box with `validate_x2d_bounds(result, dual=...)` (`256 × 256 × 260 mm` single, `235.5 × 256 × 256 mm` dual).
- Always unwrap single-solid `Part` (`result = solids[0] if len(solids) == 1 else bp.part`), guard `__main__` with `Path(sys.argv[0]).resolve() == Path(__file__).resolve()`, and pass **fresh** `build_*()` instances to `export_step(...)`.

## Step 4: Export Sequentially (Never Concurrently!)

Run **by itself** and wait for exit code `0` before launching MCP inspection tools (concurrent CLI + MCP writes cause Windows file-lock errors on `exports/*.step`):

```powershell
.\scripts\build-model.ps1 -ScriptPath "models\<category>\<slug>\src\<slug>.py"
```

Verify both `exports/<slug>.step` and `exports/<slug>.stl` exist and are non-empty (>> 1 KB; a ~300-byte `.step` means an empty header from a parented `Compound` child — see [references/build123d-patterns.md](./references/build123d-patterns.md)).

## Step 5: Mandatory DFM, Cross-Section Visual Audit & Live Viewer

1. Run FDM DFM audit on every printable `.step`:
   ```json
   gemcad_check_step(
     file_path="...\\exports\\<slug>.step",
     checks=["dfm"],
     process="fdm"
   )
   ```
   Confirm `open_shell_count == 0`, `valid_solid_count == solid_count`, `knife_edge_count == 0`, `min_mm >= 1.2`, and `0` blatant defects.
2. Render cross-sections through critical holes, bosses, or snap-fit latches:
   - `cadquery_or_build123d_execute(engine="build123d", script_path="...", extra_pythonpath=["...\\shared\\python"], section_plane="xz", section_offset_mm=0, export_step_name="_inspect_xz.step", export_stl=False, render_views=True)`
   - Repeat for `section_plane="yz"` at the hole/latch X offset if asymmetric.
   - **Visually inspect** both the 2×2 multi-view PNG and every section-cut PNG via `read_file`. Never claim geometry is valid without inspecting a fresh render.
3. Copy the clean multi-view PNG to `models/<category>/<slug>/assets/preview.png`.
4. Open the `.step` file in the live Side Panel via `gemcad_viewer_open(path_or_demo="...\\exports\\<slug>.step", tab="3d")`.

## Step 6: Protect & Sync Existing `exports/<slug>.3mf`

- If `exports/<slug>.3mf` already exists when you change `src/<slug>.py`, **never delete or overwrite it**.
- At the end of your reply, explicitly remind the user to open `exports/<slug>.3mf` in Bambu Studio, refresh the geometry (*Reload from disk* or right-click → *Replace with STL/STEP* selecting the updated `.step`), and save again.

## Step 7: Update Docs, Catalog, Work Log & Commit

1. Fill out `models/<category>/<slug>/README.md` in **Czech**: exact dimensions, X2D print settings (`Wall loops`, `infill`, `Support` mode & `On build plate only`, orientation), DFM verification summary, assembly/safety notes, and print test table.
2. Add or update the model row in `models/INDEX.md` (`📦 Ready to Print`).
3. Check the current local date with `Get-Date -Format "yyyy-MM-dd HH:mm"` and create or append to **`work-logs/YYYY-MM-DD.md`** (one file per calendar day; never append to yesterday's file).
4. Run `git status`, stage all changes, commit using Conventional Commits (`<type>: <short English message>`), and push if requested/established for the repo. Do **not** launch browser subagents or E2E tests.
