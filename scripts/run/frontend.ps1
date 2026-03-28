<#
.SYNOPSIS
    Start the NovelWriter frontend dev server (Windows).
#>
$ErrorActionPreference = 'Stop'

$Host_ = if ($env:VITE_HOST) { $env:VITE_HOST } else { '127.0.0.1' }
$Port  = if ($env:VITE_PORT) { $env:VITE_PORT } else { '5173' }

Push-Location (Join-Path $PSScriptRoot '..\..\frontend')
try {
    npm run dev -- --host $Host_ --port $Port --strictPort
} finally {
    Pop-Location
}
