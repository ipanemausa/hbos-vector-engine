#Requires -Version 7.0
param(
    [switch]$SkipSmoke
)

$ErrorActionPreference = "Stop"
$LabRoot = $PSScriptRoot
$SmokeCheck = Join-Path $LabRoot "phase_0_telemetry\smoke_check.py"
$Gatekeeper = Join-Path $LabRoot "phase_0_telemetry\gatekeeper.py"
$EvalRunner = Join-Path $LabRoot "benchmarks\run_eval.py"
$SyncScript = Join-Path $LabRoot "experiments\sync_lab_unified.py"

Write-Host "=== HBOS E2E OPERATIONAL PIPELINE (v1.2.0 / Zero-Cost / No Docker) ===" -ForegroundColor Cyan

# 1. Anti-drift guard (.env, FreeLLMAPI :3001, Qdrant Cloud 49, Drive)
if (-not $SkipSmoke) {
    Write-Host "[1/4] smoke_check.py..." -ForegroundColor Yellow
    python $SmokeCheck
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

# 2. Live Qdrant compaction test (>4000 tokens intercepted & compacted)
Write-Host "[2/4] Live >4000-token Qdrant compaction interception test..." -ForegroundColor Yellow
$bigPrompt = ("HBOS_TEST_BLOCK " * 1100) + " Reply strictly OK."
python $Gatekeeper --phase "e2e_compaction_test" --agent "gatekeeper" --max-out 20 --prompt $bigPrompt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 3. Live 5-benchmark evaluation (FreeLLMAPI :3001)
Write-Host "[3/4] Live 5-benchmark eval (auto:reasoning + CB 180s)..." -ForegroundColor Yellow
python $EvalRunner
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 4. Sync state to Drive HBOS_LAB_SYNC + Qdrant Cloud hbos_directorio
Write-Host "[4/4] Unified sync -> Drive + Qdrant Cloud..." -ForegroundColor Yellow
python $SyncScript
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== E2E PIPELINE OK (100% OPERATIONAL) ===" -ForegroundColor Green
exit 0
