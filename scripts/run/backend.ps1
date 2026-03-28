<#
.SYNOPSIS
    Start the NovelWriter backend server (Windows).
#>
$ErrorActionPreference = 'Stop'

$BackendHost = if ($env:NOVELWRITER_HOST) { $env:NOVELWRITER_HOST } else { '127.0.0.1' }
$BackendPort = if ($env:NOVELWRITER_PORT) { $env:NOVELWRITER_PORT } else { '8000' }

novelwriter serve --host $BackendHost --port $BackendPort
