<#
.SYNOPSIS
    Start backend and frontend together (Windows).
.DESCRIPTION
    Launches the backend and frontend in parallel as background jobs.
    Press Ctrl+C to stop both.
#>
$ErrorActionPreference = 'Stop'

$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..') | Select-Object -ExpandProperty Path

$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:RepoRoot
    & "$using:RepoRoot\scripts\run\backend.ps1"
}

$frontendJob = Start-Job -ScriptBlock {
    Set-Location $using:RepoRoot
    & "$using:RepoRoot\scripts\run\frontend.ps1"
}

Write-Host '[dev] Backend and frontend started as background jobs.' -ForegroundColor Cyan
Write-Host '[dev] Backend job:  ' $backendJob.Id -ForegroundColor Gray
Write-Host '[dev] Frontend job: ' $frontendJob.Id -ForegroundColor Gray
Write-Host '[dev] Press Ctrl+C to stop.' -ForegroundColor Yellow

try {
    while ($true) {
        # Surface output from both jobs
        Receive-Job -Job $backendJob -ErrorAction SilentlyContinue
        Receive-Job -Job $frontendJob -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
    }
} finally {
    Write-Host "`n[dev] Stopping jobs..." -ForegroundColor Yellow
    Stop-Job -Job $backendJob -ErrorAction SilentlyContinue
    Stop-Job -Job $frontendJob -ErrorAction SilentlyContinue
    Remove-Job -Job $backendJob -Force -ErrorAction SilentlyContinue
    Remove-Job -Job $frontendJob -Force -ErrorAction SilentlyContinue
}
