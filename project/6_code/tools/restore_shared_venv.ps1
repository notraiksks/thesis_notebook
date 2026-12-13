# Run in Rai's own PowerShell: rebuild the missing project venv Pipeline-V2\.venv from the pinned environment (since 2026-12-04; was <Thesis>\Phase_2\.venv).
# Uses the fresh-environment procedure documented in notebooks/ENVIRONMENT.md, section 2.
# No project data, labels, existing environments or model weights are deleted.
param(
    [string]$BasePython = 'C:\Users\Admin\AppData\Local\Programs\Python\Python312\python.exe'
)
$ErrorActionPreference = 'Stop'
$pipelineRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$venvRoot = Join-Path $pipelineRoot '.venv'
$venvPython = Join-Path $venvRoot 'Scripts\python.exe'
$requirements = Join-Path $pipelineRoot 'notebooks\requirements.txt'

if (-not (Test-Path -LiteralPath $BasePython -PathType Leaf)) { throw "Python 3.12 not found: $BasePython" }
if (-not (Test-Path -LiteralPath $requirements -PathType Leaf)) { throw "Pinned requirements missing: $requirements" }
if ([IO.Path]::GetFullPath($venvRoot) -ne (Join-Path $pipelineRoot '.venv')) { throw 'Unexpected venv target' }
if (Test-Path -LiteralPath (Join-Path $venvRoot 'Scripts\python.exe')) { throw "A venv already exists at $venvRoot; run ops\tools\visit.ps1 instead" }

function Invoke-CheckedThesisPython {
    param([string[]]$Arguments)
    & $env:THESIS_PY @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Python command failed with exit code $LASTEXITCODE. Stop and send the error to Codex." }
}

Write-Output "Rebuilding project venv: $venvRoot"
Write-Output 'The pinned environment includes large torch wheels; this needs internet and several GB of disk space.'
$env:THESIS_PY = $BasePython
Invoke-CheckedThesisPython -Arguments @('-c', 'import sys; assert sys.version_info[:2] == (3,12), sys.version; print(sys.version)')
Invoke-CheckedThesisPython -Arguments @('-m', 'venv', $venvRoot)
$env:THESIS_PY = $venvPython

# Exact recorded versions, including torch 2.14.1+cu130 / torchvision 0.29.1+cu130.
# --no-deps prevents resolver-driven changes; --no-cache-dir avoids retaining another wheel copy.
Invoke-CheckedThesisPython -Arguments @('-m', 'pip', 'install', '--no-cache-dir', '--no-deps', '-r', $requirements)

# Refresh the machine profile and shell variables using the normal project entry point.
. (Join-Path $pipelineRoot 'ops\tools\visit.ps1') -SkipClaude
if (-not (Test-Path -LiteralPath $venvPython)) { throw 'Project venv executable is still missing.' }
$env:THESIS_PY = $venvPython
Push-Location $pipelineRoot
try {
    Invoke-CheckedThesisPython -Arguments @('ops/tools/preflight.py')
} finally {
    Pop-Location
}
Write-Output 'RESTORE COMPLETE. Send the final preflight output to Codex.'
