#Requires -Version 7.0
param(
    [switch]$DryRun,
    [string]$Model = ""
)

$ErrorActionPreference = "Stop"
$LabRoot = Split-Path -Parent $PSScriptRoot
$SmokeCheck = Join-Path $LabRoot "phase_0_telemetry\smoke_check.py"
$Gatekeeper = Join-Path $LabRoot "phase_0_telemetry\gatekeeper.py"
$EvalRunner = Join-Path $LabRoot "benchmarks\run_eval.py"

Write-Host "=== HBOS Scientific Lab (Zero-Cost / No Docker / FreeLLMAPI-first) ===" -ForegroundColor Cyan

# Step 0: Automated anti-drift smoke check (.env, FreeLLMAPI :3001, Qdrant Cloud, Drive)
python $SmokeCheck
if ($LASTEXITCODE -ne 0 -and -not $DryRun) {
    Write-Error "smoke_check.py failed — fix drift before running lab."
    exit 1
}

# Check OS free RAM before dispatching
$os = Get-CimInstance Win32_OperatingSystem
$freeMb = [math]::Round($os.FreePhysicalMemory / 1024, 1)
$totalMb = [math]::Round($os.TotalVisibleMemorySize / 1024, 1)
$freePct = [math]::Round(($freeMb / $totalMb) * 100, 1)
Write-Host ("RAM Free: {0} MB / {1} MB ({2}%)" -f $freeMb, $totalMb, $freePct)

if ($freeMb -lt 768) {
    Write-Error "RAM_ABORT_FLOOR triggered ($freeMb MB < 768 MB). Halting."
    exit 2
}
if ($freePct -lt 35) {
    Write-Warning "Low RAM (<35%). Sequential-only dispatch enforced (concurrency=1)."
}

# Step 1: Probe FreeLLMAPI (:3001)
python $Gatekeeper --probe
if ($LASTEXITCODE -ne 0 -and -not $DryRun) {
    Write-Error "FreeLLMAPI (:3001) probe failed. Run with -DryRun or verify port 3001."
    exit 1
}

# Step 2: Run 5-benchmark suite sequentially through Gatekeeper
$evalArgs = @($EvalRunner)
if (-not [string]::IsNullOrWhiteSpace($Model)) { $evalArgs += @("--model", $Model) }
if ($DryRun) { $evalArgs += "--dry-run" }
python @evalArgs
exit $LASTEXITCODE
