<#
.SYNOPSIS
    Scaffolds a new 3D model directory from templates/model-template/.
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

# Keep .gitkeep placeholders in empty folders
[System.IO.File]::WriteAllText((Join-Path $targetDir "exports\.gitkeep"), "", $utf8NoBom)
[System.IO.File]::WriteAllText((Join-Path $targetDir "assets\.gitkeep"), "", $utf8NoBom)

# Render README.md from template preserving UTF-8 without BOM
$readmeTplPath = Join-Path $templateDir "README.md"
$readmeContent = [System.IO.File]::ReadAllText($readmeTplPath, $utf8NoBom)
$readmeContent = $readmeContent.Replace("{{TITLE}}", $Title).Replace("{{CATEGORY}}", $Category).Replace("{{SLUG}}", $Slug)
[System.IO.File]::WriteAllText((Join-Path $targetDir "README.md"), $readmeContent, $utf8NoBom)

# Generate starter .scad wired to shared Bambu Lab X2D libraries (UTF-8 without BOM)
$scadContent = @"
// $Title
// Category: $Category
// Compatible with OpenSCAD 2021.01 (UTF-8 without BOM)

include <../../../../shared/openscad/x2d_constants.scad>;
use <../../../../shared/openscad/primitives.scad>;

/* [Dimensions] */
part_width  = 60;          // [mm]
part_depth  = 40;          // [mm]
part_height = 20;          // [mm]
wall_thick  = WALL_STRUCTURAL; // [mm]
floor_thick = 1.2;         // [mm] (multiple of LAYER_H = 0.20)
corner_r    = 3.0;         // [mm]

/* [Resolution] */
`$fn = `$preview ? 48 : 128;

// Optional: uncomment to visualize Bambu Lab X2D build volume in preview
// x2d_build_volume_preview(dual = false);

module model_body() {
    hollow_rounded_box(
        size = [part_width, part_depth, part_height],
        wall = wall_thick,
        floor_h = floor_thick,
        r = corner_r,
        center_xy = true
    );
}

model_body();
"@

$scadPath = Join-Path $targetDir ("src\" + $Slug + ".scad")
[System.IO.File]::WriteAllText($scadPath, $scadContent, $utf8NoBom)

Write-Host "Created new model at: $targetDir" -ForegroundColor Green
Write-Host "  - README.md"
Write-Host "  - src\$Slug.scad"
Write-Host "  - exports\ (.gitkeep)"
Write-Host "  - assets\ (.gitkeep)"
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Edit src\$Slug.scad"
Write-Host "  2. Build STL & preview: .\scripts\build-scad.ps1 -ScadFile `"models\$Category\$Slug\src\$Slug.scad`""
Write-Host "  3. Add row to models\INDEX.md and update README.md"
