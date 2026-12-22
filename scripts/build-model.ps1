<#
.SYNOPSIS
    Runs a Build123d Python model script inside the CAD plugin's isolated venv to export STEP and STL.
.PARAMETER ScriptPath
    Path to the model's .py script (e.g. models\tech-and-desk\phone-stand\src\phone-stand.py).
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$ScriptPath
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $ScriptPath)) {
    Write-Error "Source script not found: $ScriptPath"
    exit 1
}

$resolvedScript = (Resolve-Path $ScriptPath).Path
$repoRoot = Split-Path -Parent $PSScriptRoot
$sharedPy = Join-Path $repoRoot "shared\python"

# Resolve isolated CAD Python venv (never invoke bare `python` on Windows)
$venvCandidates = @(
    $env:GEMCAD_OPENSOURCE_PYTHON,
    $env:GEMCAD_CAD_VENV_PYTHON,
    (Join-Path $env:USERPROFILE ".gemini\antigravity\plugin_data\cad\venv\Scripts\python.exe"),
    (Join-Path $env:LOCALAPPDATA "gemcad\venv\Scripts\python.exe"),
    (Join-Path $env:USERPROFILE ".cache\gemcad\venv\Scripts\python.exe")
) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }

$cadPython = $null
foreach ($candidate in $venvCandidates) {
    if (Test-Path $candidate) {
        $cadPython = $candidate
        break
    }
}

if (-not $cadPython) {
    Write-Error "Could not locate Build123d Python venv. Run gemcad_setup(adapter='opensource', install_missing_packages=True, skip_apt=True, core_only=True)."
    exit 1
}

$env:OPENBLAS_NUM_THREADS = "1"
$env:PYTHONUTF8 = "1"
if ([string]::IsNullOrWhiteSpace($env:PYTHONPATH)) {
    $env:PYTHONPATH = $sharedPy
} else {
    $env:PYTHONPATH = "$sharedPy;$($env:PYTHONPATH)"
}

Write-Host "Using Build123d Python: $cadPython" -ForegroundColor Cyan
Write-Host "Running script: $resolvedScript" -ForegroundColor Green
& $cadPython $resolvedScript
if ($LASTEXITCODE -ne 0) {
    Write-Error "Build123d export failed with exit code $LASTEXITCODE"
    exit $LASTEXITCODE
}

Write-Host "Build completed successfully." -ForegroundColor Green
