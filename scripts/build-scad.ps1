<#
.SYNOPSIS
    Compiles an OpenSCAD (.scad) file into STL and renders a preview PNG using openscad.com.
.PARAMETER ScadFile
    Path to the source .scad file.
.PARAMETER OutStl
    Optional output .stl path. Defaults to ../exports/<name>.stl when inside a model src/ folder.
.PARAMETER OutPreview
    Optional output .png path. Defaults to ../assets/preview.png when inside a model src/ folder.
.PARAMETER SkipPreview
    If set, only compiles the STL without rendering preview PNG.
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$ScadFile,

    [string]$OutStl = "",
    [string]$OutPreview = "",
    [switch]$SkipPreview
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $ScadFile)) {
    Write-Error "Source file not found: $ScadFile"
    exit 1
}

$resolvedScad = (Resolve-Path $ScadFile).Path
$scadDir = Split-Path -Parent $resolvedScad
$baseName = [System.IO.Path]::GetFileNameWithoutExtension($resolvedScad)

# Locate openscad.com (NEVER openscad.exe, which hides CLI output on Windows)
$openscadCmd = $null
$fromPath = Get-Command "openscad.com" -ErrorAction SilentlyContinue
if ($fromPath) {
    $openscadCmd = $fromPath.Source
} else {
    $candidates = @(
        "C:\Program Files\OpenSCAD\openscad.com",
        "C:\Program Files (x86)\OpenSCAD\openscad.com"
    )
    foreach ($candidate in $candidates) {
        if (Test-Path $candidate) {
            $openscadCmd = $candidate
            break
        }
    }
}

if (-not $openscadCmd) {
    Write-Error "Could not locate openscad.com. Install OpenSCAD or add it to PATH."
    exit 1
}

$parentDirName = Split-Path -Leaf $scadDir
$modelRoot = Split-Path -Parent $scadDir

if ([string]::IsNullOrWhiteSpace($OutStl)) {
    if ($parentDirName -eq "src") {
        $OutStl = Join-Path $modelRoot ("exports\" + $baseName + ".stl")
    } else {
        $OutStl = Join-Path $scadDir ($baseName + ".stl")
    }
}

if ([string]::IsNullOrWhiteSpace($OutPreview)) {
    if ($parentDirName -eq "src") {
        $OutPreview = Join-Path $modelRoot "assets\preview.png"
    } else {
        $OutPreview = Join-Path $scadDir ($baseName + ".png")
    }
}

$stlParent = Split-Path -Parent $OutStl
if (-not [string]::IsNullOrWhiteSpace($stlParent) -and -not (Test-Path $stlParent)) {
    New-Item -ItemType Directory -Path $stlParent -Force | Out-Null
}

Write-Host "Using OpenSCAD CLI: $openscadCmd" -ForegroundColor Cyan
Write-Host "Exporting STL: $OutStl" -ForegroundColor Green
& $openscadCmd -o $OutStl $resolvedScad
if ($LASTEXITCODE -ne 0) {
    Write-Error "OpenSCAD STL export failed with exit code $LASTEXITCODE"
    exit $LASTEXITCODE
}

if (-not $SkipPreview) {
    $previewParent = Split-Path -Parent $OutPreview
    if (-not [string]::IsNullOrWhiteSpace($previewParent) -and -not (Test-Path $previewParent)) {
        New-Item -ItemType Directory -Path $previewParent -Force | Out-Null
    }
    Write-Host "Rendering preview PNG: $OutPreview" -ForegroundColor Green
    # Use --render to avoid OpenSCAD 2021.01 OpenCSG crash (0xC0000005) on Windows CLI
    & $openscadCmd --render --autocenter --viewall --imgsize=1200,900 -o $OutPreview $resolvedScad
    if ($LASTEXITCODE -ne 0) {
        Write-Error "OpenSCAD preview render failed with exit code $LASTEXITCODE"
        exit $LASTEXITCODE
    }
}

Write-Host "Build completed successfully." -ForegroundColor Green
