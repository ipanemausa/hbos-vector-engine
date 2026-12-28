<#
  HBOS Daily Reel Pipeline (v1.0.0) — Executable Guardrails, Sandbox & Workforce Check
  Laws: L1 ($0, :3001/Qdrant HTTPS), L2 (R30=0), L4 (auto_publish=false), L9 (RAM guard)
#>
param(
    [switch]$DryRun = $true
)

$ErrorActionPreference = "Stop"
$dateStr = Get-Date -Format "yyyy-MM-dd"
$ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"
$repoRoot = "c:\Users\ipane\hbos-deploy\hbos-vector-engine"
$ordersDir = "G:\My Drive\SISTEMA-PC\ORDENES"
$resultsDir = "G:\My Drive\SISTEMA-PC\RESULTADOS"
$auditOut = Join-Path $resultsDir "REEL-PIPELINE-AUDIT-$dateStr.json"

# --- LAYER 0: L9 RAM GUARD ---
$os = Get-CimInstance Win32_OperatingSystem
$ramFreeGB = [math]::Round($os.FreePhysicalMemory / 1MB, 2)
$ramTotalGB = [math]::Round($os.TotalVisibleMemorySize / 1MB, 2)
$ramMode = if ($ramFreeGB -lt 0.75) { "ABORT_LOW_RAM" } elseif ($ramFreeGB -lt 2.0) { "SEQUENTIAL_M_M_1" } else { "READY_NORMAL" }
Write-Output "[GUARD-L9] RAM_FREE=${ramFreeGB}GB/${ramTotalGB}GB -> MODE=$ramMode"
if ($ramMode -eq "ABORT_LOW_RAM") {
    throw "L9 ABORT: Free RAM below 0.75 GB floor."
}

# --- LAYER 1: BACK-END SMOKE CHECK (:3001, Qdrant Cloud, Drive) ---
$smokeRaw = python (Join-Path $repoRoot "hbos_lab\phase_0_telemetry\smoke_check.py") | Out-String
$smokeJson = $smokeRaw | ConvertFrom-Json
if (-not $smokeJson.ok) {
    throw "PHASE-0 FAIL: smoke_check.py returned ok=false"
}
Write-Output "[GUARD-P0] smoke_check=PASS | models=$($smokeJson.checks.freellmapi_3001.models_count) | qdrant_cols=$($smokeJson.checks.qdrant_cloud.collections_count)"

# --- LAYER 2: WORKFORCE ORDER & R30 SECRET SCAN (SANDBOX) ---
$orderFiles = @(Get-ChildItem $ordersDir -File -Filter "REEL-DIARIO-*.md" -ErrorAction SilentlyContinue)
$secretHits = 0
$orderVerdicts = @()

foreach ($f in $orderFiles) {
    $txt = Get-Content $f.FullName -Raw -Encoding UTF8
    $hasSecret = ($txt -match "(?i)(sk-[a-z0-9]{16,}|nvapi-[a-z0-9]{16,}|api[_-]?key\s*[:=]\s*['""]?[a-z0-9_-]{16,}|password\s*[:=]\s*\S+)")
    if ($hasSecret) { $secretHits++ }
    $hasHook = ($txt -match "(?i)hook|gancho")
    $hasSource = ($txt -match "(?i)https?://")
    $orderVerdicts += [PSCustomObject]@{
        file       = $f.Name
        r30_clean  = (-not $hasSecret)
        has_hook   = $hasHook
        has_source = $hasSource
        l4_gate    = "AWAITING_GUILLERMO_WORD"
    }
}

$verdict = if ($secretHits -gt 0) { "FAIL_R30_SECRET_DETECTED" } elseif ($orderFiles.Count -eq 0) { "READY_AWAITING_ARCHER_ORDER" } else { "READY_FOR_PRODUCTION" }

$report = [PSCustomObject]@{
    schema_version = "1.0.0"
    timestamp      = $ts
    dry_run        = [bool]$DryRun
    auto_publish   = $false
    ram_free_gb    = $ramFreeGB
    ram_mode       = $ramMode
    models_3001    = $smokeJson.checks.freellmapi_3001.models_count
    qdrant_cols    = $smokeJson.checks.qdrant_cloud.collections_count
    drive_ok       = $smokeJson.checks.drive_sync.ok
    orders_found   = $orderFiles.Count
    secret_hits    = $secretHits
    verdict        = $verdict
    orders         = $orderVerdicts
}

$report | ConvertTo-Json -Depth 5 | Set-Content -Path $auditOut -Encoding UTF8
Write-Output "[AUDIT] SAVED=$auditOut | VERDICT=$verdict | ORDERS=$($orderFiles.Count) | R30_HITS=$secretHits | AUTO_PUBLISH=false"
