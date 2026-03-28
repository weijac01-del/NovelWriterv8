<#
.SYNOPSIS
    Start the NovelWriter backend server (Windows).
#>
$ErrorActionPreference = 'Stop'

$Host_ = if ($env:NOVELWRITER_HOST) { $env:NOVELWRITER_HOST } else { '127.0.0.1' }
$Port  = if ($env:NOVELWRITER_PORT) { $env:NOVELWRITER_PORT } else { '8000' }

novelwriter serve --host $Host_ --port $Port
