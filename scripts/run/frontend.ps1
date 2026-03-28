<#
.SYNOPSIS
    Start the NovelWriter frontend dev server (Windows).
#>
$ErrorActionPreference = 'Stop'

$ViteHost = if ($env:VITE_HOST) { $env:VITE_HOST } else { '127.0.0.1' }
$VitePort = if ($env:VITE_PORT) { $env:VITE_PORT } else { '5173' }

Push-Location (Join-Path $PSScriptRoot '..\..\frontend')
try {
    npm run dev -- --host $ViteHost --port $VitePort --strictPort
} finally {
    Pop-Location
}
