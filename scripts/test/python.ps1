<#
.SYNOPSIS
    Run the backend Python test suite (Windows).
#>
$ErrorActionPreference = 'Stop'

pytest @args
