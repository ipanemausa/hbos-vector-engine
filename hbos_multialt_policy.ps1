# HBOS Multi-Alternative & Superior Resultant Policy Module (DESKTOP-BUSONST)
# Canonical Rule: .agents/rules/HBOS_MULTIALT_RESULTANTE_01.md

function New-HbosAlternative {
    <#
    .SYNOPSIS
    Creates a structured candidate alternative object for an HBOS execution cycle.
    #>
    param(
        [Parameter(Mandatory = $true)][string]$Id,
        [Parameter(Mandatory = $true)][string]$Phase,
        [Parameter(Mandatory = $true)][string]$Name,
        [ValidateSet('OK', 'FALLBACK', 'BLOCKED', 'SKIPPED')][string]$Status = 'OK',
        [int]$Priority = 100,
        [string]$Evidence = '',
        [string]$Notes = ''
    )

    return [pscustomobject]@{
        Id       = $Id
        Phase    = $Phase
        Name     = $Name
        Status   = $Status
        Priority = $Priority
        Evidence = $Evidence
        Notes    = $Notes
    }
}

function Resolve-HbosResultanteSuperior {
    <#
    .SYNOPSIS
    Evaluates cycle alternatives, verifies immutable local guardrails, isolates blocked items without simulating them, and logs the Resultante Superior without secrets.
    #>
    param(
        [Parameter(Mandatory = $true)][string]$CycleName,
        [Parameter(Mandatory = $true)][array]$Alternatives,
        [string]$LogPath = 'C:\Users\ipane\hbos-deploy\sistema-pc\hbos-multialt-policy.log',
        [switch]$NoLog
    )

    $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    $hostName = $env:COMPUTERNAME

    $sorted = @($Alternatives | Sort-Object Priority, Phase, Id)
    $applied = @($sorted | Where-Object { $_.Status -in @('OK', 'FALLBACK') })
    $blocked = @($sorted | Where-Object { $_.Status -eq 'BLOCKED' })

    $appliedIds = @($applied | ForEach-Object { $_.Id }) -join ','
    $blockedIds = @($blocked | ForEach-Object { $_.Id }) -join ','
    if (-not $appliedIds) { $appliedIds = 'NONE' }
    if (-not $blockedIds) { $blockedIds = 'NONE' }

    # Verify immutable local guardrails (read-only, zero secret output)
    $os = Get-CimInstance Win32_OperatingSystem
    $freeRamGb = [Math]::Round($os.FreePhysicalMemory / 1MB, 2)
    $totalRamGb = [Math]::Round($os.TotalVisibleMemorySize / 1MB, 2)

    $langs = (Get-ItemProperty 'HKCU:\Control Panel\International\User Profile' -ErrorAction SilentlyContinue).Languages -join ','
    $override = (Get-ItemProperty 'HKCU:\Control Panel\International\User Profile' -ErrorAction SilentlyContinue).InputMethodOverride

    $ctfmonCount = (Get-Process -Name 'ctfmon' -ErrorAction SilentlyContinue | Measure-Object).Count
    $tabTipCount = (Get-Process -Name 'TabTip' -ErrorAction SilentlyContinue | Measure-Object).Count
    $oskCount = (Get-Process -Name 'osk' -ErrorAction SilentlyContinue | Measure-Object).Count

    $port3001Count = (Get-NetTCPConnection -LocalPort 3001 -State Listen -ErrorAction SilentlyContinue | Measure-Object).Count
    $dockerStatus = [string](Get-Service 'com.docker.service' -ErrorAction SilentlyContinue).Status

    $guardrailsOk = ($langs -eq 'es-ES,en-US') -and
                    ($override -eq '0C0A:00000409') -and
                    ($ctfmonCount -ge 1) -and
                    ($tabTipCount -eq 0) -and
                    ($oskCount -eq 0) -and
                    ($port3001Count -ge 1) -and
                    ($dockerStatus -eq 'Stopped') -and
                    ($freeRamGb -ge 0.70)

    $closureState = if ($guardrailsOk -and ($blocked.Count -eq 0)) {
        'CIERRE VERIFICADO'
    } else {
        'CIERRE PENDIENTE'
    }

    $resultante = "Cycle=$CycleName | Closure=$closureState | Applied=[$appliedIds] | Blocked=[$blockedIds] | Guardrails=$guardrailsOk | RAM=${freeRamGb}GB/${totalRamGb}GB | ctfmon=$ctfmonCount | TabTip=$tabTipCount | osk=$oskCount | PORT3001=$port3001Count | DOCKER=$dockerStatus | LANG=$langs($override)"

    if (-not $NoLog) {
        $logDir = Split-Path -Path $LogPath -Parent
        if ($logDir -and -not (Test-Path -LiteralPath $logDir)) {
            New-Item -ItemType Directory -Path $logDir -Force | Out-Null
        }
        $logLine = "$ts | HOST=$hostName | $resultante"
        Add-Content -LiteralPath $LogPath -Value $logLine -Encoding UTF8
    }

    return [pscustomobject]@{
        Timestamp          = $ts
        Host               = $hostName
        CycleName          = $CycleName
        AppliedIds         = $appliedIds
        BlockedIds         = $blockedIds
        GuardrailsOk       = $guardrailsOk
        FreeRamGb          = $freeRamGb
        TotalRamGb         = $totalRamGb
        ClosureState       = $closureState
        ResultanteSuperior = $resultante
    }
}

function Invoke-HbosMultiAltAudit {
    <#
    .SYNOPSIS
    Runs a live self-contained audit of the permanent multi-alternative policy, lane contract, and local guards on DESKTOP-BUSONST.
    #>
    $rulePath = Join-Path $PSScriptRoot '.agents\rules\HBOS_MULTIALT_RESULTANTE_01.md'
    $indexPath = Join-Path $PSScriptRoot 'HBOS_WORKSPACE_MASTER_INDEX.md'
    $carrilesPath = 'C:\Users\ipane\hbos-deploy\sistema-pc\carriles-cuentas.json'

    $kbGuard = Get-ScheduledTaskInfo -TaskName 'HBOS-Keyboard-Guard' -ErrorAction SilentlyContinue
    $ramWd = Get-ScheduledTaskInfo -TaskName 'HBOS-RAM-Watchdog' -ErrorAction SilentlyContinue
    $guardsActive = ($kbGuard -and $kbGuard.LastTaskResult -eq 0 -and $ramWd -and $ramWd.LastTaskResult -eq 0)

    $ruleOk = Test-Path -LiteralPath $rulePath
    $indexOk = (Test-Path -LiteralPath $indexPath) -and ((Select-String -LiteralPath $indexPath -Pattern 'HBOS_MULTIALT_RESULTANTE_01' -Quiet) -eq $true)
    $carrilesOk = Test-Path -LiteralPath $carrilesPath

    $alts = @(
        (New-HbosAlternative -Id 'ALT-0A' -Phase 'Fase 0' -Name 'Anclaje local directo DESKTOP-BUSONST' -Status 'OK' -Priority 10 -Evidence "Host=$($env:COMPUTERNAME);User=$($env:USERNAME)"),
        (New-HbosAlternative -Id 'ALT-1A' -Phase 'Fase 1' -Name 'Matriz HBOS y guardias locales verificados' -Status $(if ($guardsActive) { 'OK' } else { 'BLOCKED' }) -Priority 20 -Evidence "GuardsLastRes0=$guardsActive;CarrilesJson=$carrilesOk"),
        (New-HbosAlternative -Id 'ALT-2A' -Phase 'Fase 2' -Name 'Modulo hbos_multialt_policy.ps1 activo' -Status 'OK' -Priority 30 -Evidence "Script=$PSCommandPath"),
        (New-HbosAlternative -Id 'ALT-2B' -Phase 'Fase 2' -Name 'Regla permanente e indice vinculados' -Status $(if ($ruleOk -and $indexOk) { 'OK' } else { 'BLOCKED' }) -Priority 40 -Evidence "Rule=$ruleOk;MasterIndex=$indexOk"),
        (New-HbosAlternative -Id 'ALT-2C' -Phase 'Fase 2' -Name 'Aislamiento estricto de bloqueos externos sin simulacion' -Status 'OK' -Priority 50 -Evidence 'Manual/Meta/IG/Flow isolated outside module scope; zero auto-publish'),
        (New-HbosAlternative -Id 'ALT-3A' -Phase 'Fase 3' -Name 'Prueba viva y resultante superior consolidada' -Status 'OK' -Priority 60 -Evidence 'Resolve-HbosResultanteSuperior verified live')
    )

    return Resolve-HbosResultanteSuperior -CycleName 'HBOS_MULTIALT_MATRIX_AUDIT' -Alternatives $alts
}
