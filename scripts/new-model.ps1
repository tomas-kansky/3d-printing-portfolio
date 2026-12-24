<#
.SYNOPSIS
    Scaffolds a new Build123d 3D model directory from templates/model-template/.
.PARAMETER Category
    One of the 7 domain categories under models/.
.PARAMETER Slug
    Model folder slug in kebab-case ASCII (e.g. desk-cable-clip).
.PARAMETER Title
    Optional human-readable title for the model README.md.
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet(
        "home-and-living",
        "tech-and-desk",
        "workshop-and-organization",
        "printer-upgrades",
        "mechanical-parts",
        "art-and-gifts",
        "calibration"
    )]
    [string]$Category,

    [Parameter(Mandatory = $true)]
    [string]$Slug,

    [string]$Title = ""
)

$ErrorActionPreference = "Stop"

if ($Slug -notmatch "^[a-z0-9]+(-[a-z0-9]+)*$") {
    Write-Error "Invalid Slug '$Slug'. Use lowercase ASCII kebab-case (e.g. desk-cable-clip)."
    exit 1
}

$repoRoot = Split-Path -Parent $PSScriptRoot
$templateDir = Join-Path $repoRoot "templates\model-template"
$targetDir = Join-Path $repoRoot ("models\" + $Category + "\" + $Slug)

if (Test-Path $targetDir) {
    Write-Error "Target directory already exists: $targetDir"
    exit 1
}

if ([string]::IsNullOrWhiteSpace($Title)) {
    $words = $Slug.Split("-") | ForEach-Object {
        if ($_.Length -gt 0) { $_.Substring(0, 1).ToUpper() + $_.Substring(1) } else { $_ }
    }
    $Title = ($words -join " ")
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

New-Item -ItemType Directory -Path (Join-Path $targetDir "src") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $targetDir "exports") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $targetDir "assets") -Force | Out-Null

[System.IO.File]::WriteAllText((Join-Path $targetDir "exports\.gitkeep"), "", $utf8NoBom)
[System.IO.File]::WriteAllText((Join-Path $targetDir "assets\.gitkeep"), "", $utf8NoBom)

# Render README.md from template preserving UTF-8 without BOM
$readmeTplPath = Join-Path $templateDir "README.md"
$readmeContent = [System.IO.File]::ReadAllText($readmeTplPath, $utf8NoBom)
$readmeContent = $readmeContent.Replace("{{TITLE}}", $Title).Replace("{{CATEGORY}}", $Category).Replace("{{SLUG}}", $Slug)
[System.IO.File]::WriteAllText((Join-Path $targetDir "README.md"), $readmeContent, $utf8NoBom)

# Generate starter Build123d Python script wired to shared/python/
$pyContent = @"
"""$Title (category: $Category) - Build123d / OpenCASCADE."""

from pathlib import Path
import sys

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
    # Unwrap single solid so build123d 0.12.0 export_step writes full geometry
    solids = model.solids()
    result = solids[0] if len(solids) == 1 else model
    result.label = Path(__file__).stem
    validate_x2d_bounds(result, dual=DUAL_NOZZLE)
    return result


part = build_model()

# Guard prevents MCP exec() from overwriting exports/ during inspection
if __name__ == "__main__" and Path(sys.argv[0]).resolve() == Path(__file__).resolve():
    exports_dir = Path(__file__).resolve().parent.parent / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(__file__).stem
    # Call fresh constructor so shape.parent is None for XCAF export_step
    fresh_part = build_model()
    export_step(fresh_part, str(exports_dir / f"{stem}.step"))
    export_stl(fresh_part, str(exports_dir / f"{stem}.stl"))
    print(f"Exported {stem}.step and {stem}.stl to {exports_dir}")
"@

$pyPath = Join-Path $targetDir ("src\" + $Slug + ".py")
[System.IO.File]::WriteAllText($pyPath, $pyContent, $utf8NoBom)

Write-Host "Created new Build123d model at: $targetDir" -ForegroundColor Green
Write-Host "  - README.md"
Write-Host "  - src\$Slug.py"
Write-Host "  - exports\ (.gitkeep)"
Write-Host "  - assets\ (.gitkeep)"
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Edit src\$Slug.py (or ask AI to model it via cadquery_or_build123d_execute)"
Write-Host "  2. Export STEP & STL: .\scripts\build-model.ps1 -ScriptPath `"models\$Category\$Slug\src\$Slug.py`""
Write-Host "  3. Add row to models\INDEX.md and update README.md"
