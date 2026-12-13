# visit.ps1 (Pipeline-V2) -- one command at the start of every session (internet-cafe PC or laptop). No admin rights needed.
# ASCII only on purpose (Windows PowerShell 5.1 misreads UTF-8 without a BOM).
#
# Standalone since 2026-12-04 (Rai): nothing outside the Pipeline-V2 folder is used. It puts back Python 3.12 (from the
# python-3.12*.exe installer kept on the SSD, e.g. <drive>:\Setup) and Claude Code after a cafe restart, then runs
# ops/tools/session_start.py: machine profile from the GPU, repair / re-point the project venv Pipeline-V2\.venv for today's
# drive letter, Claude Code env. It leaves you in the Pipeline-V2 folder.
#
# USAGE (use today's drive letter; dot-source it with the leading dot so PATH changes stay in your window):
#
#   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
#   . E:\Documents\Thesis\Pipeline-V2\ops\tools\visit.ps1
#
# Options:  -PythonInstaller <path to python-3.12.x-amd64.exe>   -SkipClaude
param(
    [string]$PythonInstaller = "",
    [switch]$SkipClaude
)

$prevEAP = $ErrorActionPreference
$ErrorActionPreference = "Stop"

function Say([string]$m) { Write-Host ""; Write-Host "== $m" -ForegroundColor Cyan }
function Ok([string]$m) { Write-Host "   ok: $m" -ForegroundColor Green }
function Warn([string]$m) { Write-Host "   WARN: $m" -ForegroundColor Yellow }
function Refresh-Path {
    $m = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $u = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$m;$u;$env:USERPROFILE\.local\bin"
}
function Probe-Native([string]$Exe, [string[]]$ArgList) {
    # run a native command whose failure is an expected answer (stderr must not become a terminating error in Windows PowerShell 5.1)
    $old = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { $out = & $Exe @ArgList 2>$null; $code = $LASTEXITCODE } catch { $out = $null; $code = 1 } finally { $ErrorActionPreference = $old }
    return @{ Code = $code; Out = $out }
}
function Find-Py312 {
    $pyCmd = Get-Command py -ErrorAction SilentlyContinue
    if ($pyCmd) {
        $r = Probe-Native "py" @("-3.12", "-c", "import sys;print(sys.executable)")
        if ($r.Code -eq 0 -and $r.Out) { return ($r.Out | Select-Object -First 1).ToString().Trim() }
    }
    $direct = Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"
    if (Test-Path $direct) { return $direct }
    return $null
}
function Find-PythonInstaller([string]$drive, [string]$v2Root) {
    if ($PythonInstaller -and (Test-Path $PythonInstaller)) { return $PythonInstaller }
    $dirs = @($v2Root, (Split-Path -Parent $v2Root), "$drive\", "$drive\Setup", "$drive\Installers", "$drive\installers", "$drive\Tools", "$drive\Downloads", "$drive\Software")
    foreach ($d in $dirs) {
        if ($d -and (Test-Path $d)) {
            $f = Get-ChildItem -Path $d -Filter "python-3.12*.exe" -File -ErrorAction SilentlyContinue | Select-Object -First 1
            if ($f) { return $f.FullName }
        }
    }
    $f = Get-ChildItem -Path "$drive\" -Filter "python-3.12*.exe" -File -Recurse -Depth 2 -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($f) { return $f.FullName }
    return $null
}

try {
    # ---- where is Pipeline-V2? ------------------------------------------------------------------------------------------------------
    $v2Tools = $PSScriptRoot
    $v2Root = Split-Path -Parent (Split-Path -Parent $v2Tools)
    $drive = Split-Path -Qualifier $v2Root
    Say "Pipeline-V2: $v2Root   (drive $drive)"
    if ($v2Root -match " ") { Warn "the path contains spaces; some commands in the docs assume none" }
    $free = [math]::Round((Get-PSDrive ($drive.TrimEnd(":"))).Free / 1GB, 1)
    Ok "$free GB free on $drive"

    # ---- Python 3.12 -----------------------------------------------------------------------------------------------------------------
    Say "Python 3.12"
    $py = Find-Py312
    if (-not $py) {
        $inst = Find-PythonInstaller $drive $v2Root
        if (-not $inst) { throw "Python 3.12 is not installed and no python-3.12*.exe installer was found on $drive. Pass -PythonInstaller <path>." }
        Write-Host "   installing $inst for the current user (no admin) ..."
        $p = Start-Process -FilePath $inst -ArgumentList "/quiet", "InstallAllUsers=0", "PrependPath=1", "Include_launcher=1", "Include_test=0", "Include_doc=0", "Shortcuts=0" -Wait -PassThru
        if ($p.ExitCode -ne 0) { throw "the Python installer returned $($p.ExitCode); run it by hand: $inst (choose 'Install for me only')" }
        Refresh-Path
        $py = Find-Py312
        if (-not $py) { throw "Python installed but not found; open a new PowerShell window and run this script again" }
    }
    Ok "$py  ($(& $py --version))"

    # ---- Claude Code (native installer: no Node, no execution policy needed) --------------------------------------------------------------
    if (-not $SkipClaude) {
        Say "Claude Code"
        Refresh-Path
        if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
            Write-Host "   installing with the native installer ..."
            Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
            Refresh-Path
        }
        if (Get-Command claude -ErrorAction SilentlyContinue) { Ok "$((& claude --version) | Select-Object -First 1)" }
        else { Warn "claude is still not on PATH: open a NEW PowerShell window, or fallback: install Node 22+ and run  npm install -g @anthropic-ai/claude-code" }
    }

    # ---- Pipeline-V2 session start: machine profile, venv repair / re-point, env files ----------------------------------------------------
    Say "Pipeline-V2 session start"
    $ss = Join-Path $v2Tools "session_start.py"
    $r = Probe-Native $py @($ss)
    $r.Out | ForEach-Object { Write-Host $_ }
    if ($r.Code -eq 0) {
        Set-Location $v2Root
        $env:THESIS_PY = Join-Path $v2Root ".venv\Scripts\python.exe"
        Write-Host "   You are now in $v2Root. Next:  claude      (then /login if asked, then /thesis-orient)" -ForegroundColor Green
    } else {
        Warn "Pipeline-V2 session start reported a problem (see above)."
    }
}
catch {
    Write-Host ""
    Write-Host "STOPPED: $($_.Exception.Message)" -ForegroundColor Red
}
finally {
    $ErrorActionPreference = $prevEAP
}
