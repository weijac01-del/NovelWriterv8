<#
.SYNOPSIS
    Setup and launch script for NovelWriter (Windows, beginner-friendly).

.DESCRIPTION
    This script validates prerequisites, attempts installation/recovery for common issues,
    creates/uses a Python virtual environment, installs backend/frontend dependencies,
    and launches backend + frontend in separate windows.

    It is intentionally defensive and verbose so non-technical users can follow progress.
#>

[CmdletBinding()]
param(
    [string]$PreferredRepoRoot = '',
    [int]$BackendPort = 8000,
    [int]$FrontendPort = 5173,
    [switch]$SkipBrowserOpen,
    [switch]$PauseOnSuccess
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# -----------------------------
# Utility / logging helpers
# -----------------------------

$script:Step = 'startup'
$script:Failed = $false

function Write-Section {
    param([string]$Title)
    Write-Host "`n============================================================" -ForegroundColor Cyan
    Write-Host "[SECTION] $Title" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
}

function Write-Info { param([string]$Message) Write-Host "[INFO] $Message" -ForegroundColor Gray }
function Write-Ok { param([string]$Message) Write-Host "[OK]   $Message" -ForegroundColor Green }
function Write-Warn { param([string]$Message) Write-Host "[WARN] $Message" -ForegroundColor Yellow }
function Write-Err { param([string]$Message) Write-Host "[ERR]  $Message" -ForegroundColor Red }

function Pause-BeforeExit {
    param(
        [string]$Message = 'Press Enter to close this window.'
    )
    Write-Host ''
    Read-Host $Message | Out-Null
}

function Fail-Step {
    param(
        [string]$Step,
        [string]$Message,
        [string]$Command = '',
        [string]$StdOut = '',
        [string]$StdErr = '',
        [string[]]$LikelyCauses = @(),
        [string[]]$NextActions = @()
    )

    $script:Failed = $true
    Write-Host "`n==================== FAILURE DIAGNOSTICS ====================" -ForegroundColor Red
    Write-Err "Step: $Step"
    Write-Err "Message: $Message"

    if ($Command) {
        Write-Host ''
        Write-Err "Command that failed:"
        Write-Host "  $Command" -ForegroundColor Red
    }

    if ($StdOut) {
        Write-Host ''
        Write-Host '[Captured STDOUT]' -ForegroundColor DarkYellow
        Write-Host $StdOut
    }

    if ($StdErr) {
        Write-Host ''
        Write-Host '[Captured STDERR]' -ForegroundColor DarkYellow
        Write-Host $StdErr
    }

    if ($LikelyCauses.Count -gt 0) {
        Write-Host ''
        Write-Host 'Likely reasons:' -ForegroundColor Yellow
        foreach ($cause in $LikelyCauses) { Write-Host "  - $cause" -ForegroundColor Yellow }
    }

    if ($NextActions.Count -gt 0) {
        Write-Host ''
        Write-Host 'Suggested next actions:' -ForegroundColor Cyan
        foreach ($action in $NextActions) { Write-Host "  - $action" -ForegroundColor Cyan }
    }

    Write-Host "============================================================`n" -ForegroundColor Red
    Pause-BeforeExit -Message 'Setup failed. Press Enter after reading the diagnostics.'
    exit 1
}

function Test-CommandExists {
    param([Parameter(Mandatory=$true)][string]$Name)
    return [bool](Get-Command -Name $Name -ErrorAction SilentlyContinue)
}

function Invoke-LoggedCommand {
    param(
        [Parameter(Mandatory=$true)][string]$Step,
        [Parameter(Mandatory=$true)][string]$FilePath,
        [string[]]$Arguments = @(),
        [string]$WorkingDirectory = (Get-Location).Path,
        [switch]$AllowFailure
    )

    $argString = if ($Arguments.Count -gt 0) { $Arguments -join ' ' } else { '' }
    $cmdString = "$FilePath $argString".Trim()
    Write-Info "[$Step] Running: $cmdString"

    $stdout = ''
    $stderr = ''

    try {
        $psi = [System.Diagnostics.ProcessStartInfo]::new()
        $psi.FileName = $FilePath
        $psi.WorkingDirectory = $WorkingDirectory
        $psi.UseShellExecute = $false
        $psi.CreateNoWindow = $true
        $psi.RedirectStandardOutput = $true
        $psi.RedirectStandardError = $true

        foreach ($arg in $Arguments) {
            [void]$psi.ArgumentList.Add([string]$arg)
        }

        $proc = [System.Diagnostics.Process]::new()
        $proc.StartInfo = $psi
        [void]$proc.Start()

        $stdout = $proc.StandardOutput.ReadToEnd()
        $stderr = $proc.StandardError.ReadToEnd()
        $proc.WaitForExit()

        if ($proc.ExitCode -ne 0 -and -not $AllowFailure) {
            Fail-Step -Step $Step -Message "Command exited with code $($proc.ExitCode)." -Command $cmdString -StdOut $stdout -StdErr $stderr
        }

        return [PSCustomObject]@{
            ExitCode = $proc.ExitCode
            StdOut   = $stdout
            StdErr   = $stderr
            Command  = $cmdString
        }
    }
    catch {
        if (-not $AllowFailure) {
            Fail-Step -Step $Step -Message $_.Exception.Message -Command $cmdString -StdOut $stdout -StdErr $stderr -LikelyCauses @(
                'The command may not be installed or not available in PATH.',
                'PowerShell may not have permission to execute this program.',
                'An antivirus or endpoint policy may be blocking the command.'
            )
        }

        return [PSCustomObject]@{
            ExitCode = 99999
            StdOut   = $stdout
            StdErr   = "$stderr`n$($_.Exception.Message)"
            Command  = $cmdString
        }
    }
}

function Get-ListeningProcessInfo {
    param([Parameter(Mandatory=$true)][int]$Port)

    try {
        if (Get-Command Get-NetTCPConnection -ErrorAction SilentlyContinue) {
            $conn = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue | Select-Object -First 1
            if ($conn) {
                $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
                return [PSCustomObject]@{
                    InUse = $true
                    Port = $Port
                    PID = $conn.OwningProcess
                    ProcessName = if ($proc) { $proc.ProcessName } else { 'Unknown' }
                }
            }
        }
    } catch {}

    try {
        $line = netstat -ano -p tcp | Select-String -Pattern ":$Port\s+.*LISTENING\s+(\d+)" | Select-Object -First 1
        if ($line) {
            $pid = [int]([regex]::Match($line.Line, '(\d+)$').Groups[1].Value)
            $proc = Get-Process -Id $pid -ErrorAction SilentlyContinue
            return [PSCustomObject]@{
                InUse = $true
                Port = $Port
                PID = $pid
                ProcessName = if ($proc) { $proc.ProcessName } else { 'Unknown' }
            }
        }
    } catch {}

    return [PSCustomObject]@{ InUse = $false; Port = $Port; PID = $null; ProcessName = $null }
}

function Test-ExecutionPolicyReadiness {
    Write-Section 'PowerShell Safety / Execution Policy'

    $policies = Get-ExecutionPolicy -List
    Write-Info 'Current execution policy table:'
    $policies | Format-Table -AutoSize | Out-String | Write-Host

    $effective = Get-ExecutionPolicy
    Write-Info "Effective execution policy: $effective"

    if ($effective -in @('Restricted', 'AllSigned')) {
        Write-Warn "Your execution policy ($effective) can block scripts."
        Write-Warn 'If this script was blocked before running, open PowerShell as Administrator and run:'
        Write-Host '  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned' -ForegroundColor Yellow
        Write-Warn 'Then close/reopen PowerShell and run this script again.'
    } else {
        Write-Ok 'Execution policy looks compatible with running this script.'
    }
}

function Resolve-RepoRoot {
    Write-Section 'Locate Repository Root'

    $candidates = @()
    if ($PreferredRepoRoot) { $candidates += $PreferredRepoRoot }
    # The script lives in scripts/, so the repo root is one level up
    $scriptDir = Split-Path -Parent $PSCommandPath
    if ($scriptDir) {
        $candidates += (Split-Path -Parent $scriptDir)
        $candidates += $scriptDir
    }
    $candidates += (Get-Location).Path

    $resolved = $null
    foreach ($candidate in ($candidates | Select-Object -Unique)) {
        if (-not $candidate) { continue }
        Write-Info "Checking candidate path: $candidate"
        if (Test-Path -Path $candidate -PathType Container) {
            $hasPyproject = Test-Path (Join-Path $candidate 'pyproject.toml')
            $hasFrontend = Test-Path (Join-Path $candidate 'frontend\package.json')
            if ($hasPyproject -and $hasFrontend) {
                $resolved = (Resolve-Path $candidate).Path
                break
            }
        }
    }

    if (-not $resolved) {
        Fail-Step -Step 'Locate Repository Root' -Message 'Could not find a valid NovelWriter repo root.' -LikelyCauses @(
            'Script was not run from inside the repository.',
            'Script was moved outside the repository.',
            'Required files (pyproject.toml or frontend\package.json) are missing.'
        ) -NextActions @(
            'Run this script from the NovelWriter repository root directory.',
            'Or pass the repo root explicitly: .\scripts\setup_and_run_novelwriter.ps1 -PreferredRepoRoot C:\path\to\NovelWriterv2',
            'Confirm these files exist: pyproject.toml and frontend\package.json'
        )
    }

    Set-Location -Path $resolved
    Write-Ok "Using repository root: $resolved"

    $expectedPaths = @(
        'pyproject.toml',
        'src',
        'frontend',
        'frontend\package.json'
    )

    foreach ($p in $expectedPaths) {
        if (-not (Test-Path (Join-Path $resolved $p))) {
            Fail-Step -Step 'Repository Validation' -Message "Expected path missing: $p"
        }
    }

    Write-Ok 'Repository structure checks passed.'
    return $resolved
}

function Try-InstallWithWinget {
    param(
        [Parameter(Mandatory=$true)][string]$Step,
        [Parameter(Mandatory=$true)][string]$WingetId,
        [Parameter(Mandatory=$true)][string]$FriendlyName
    )

    if (-not (Test-CommandExists -Name 'winget')) {
        Write-Warn "winget is not available. Cannot auto-install $FriendlyName."
        return $false
    }

    Write-Info "Attempting to install $FriendlyName via winget..."
    $result = Invoke-LoggedCommand -Step $Step -FilePath 'winget' -Arguments @(
        'install', '--id', $WingetId, '-e', '--accept-source-agreements', '--accept-package-agreements', '--silent'
    ) -AllowFailure

    if ($result.ExitCode -eq 0) {
        Write-Ok "$FriendlyName install command completed."
        return $true
    }

    Write-Warn "winget could not install $FriendlyName automatically (exit code $($result.ExitCode))."
    return $false
}

function Resolve-PythonCommand {
    Write-Section 'Checking Python'

    $pyCandidates = @()

    if (Test-CommandExists -Name 'py') {
        $ver = Invoke-LoggedCommand -Step 'Python Version Check' -FilePath 'py' -Arguments @('-3', '--version') -AllowFailure
        if ($ver.ExitCode -eq 0) {
            Write-Ok "Found Python launcher: py -3 ($($ver.StdOut.Trim()))"
            $pyCandidates += ,@('py', @('-3'))
        } else {
            $ver2 = Invoke-LoggedCommand -Step 'Python Version Check' -FilePath 'py' -Arguments @('--version') -AllowFailure
            if ($ver2.ExitCode -eq 0) {
                Write-Ok "Found Python launcher: py ($($ver2.StdOut.Trim()))"
                $pyCandidates += ,@('py', @())
            }
        }
    }

    if (Test-CommandExists -Name 'python') {
        $ver = Invoke-LoggedCommand -Step 'Python Version Check' -FilePath 'python' -Arguments @('--version') -AllowFailure
        if ($ver.ExitCode -eq 0) {
            Write-Ok "Found python executable: $($ver.StdOut.Trim())"
            $pyCandidates += ,@('python', @())
        }
    }

    if ($pyCandidates.Count -eq 0) {
        Write-Warn 'Python not found in PATH. Will try to install Python 3 via winget.'
        $installed = Try-InstallWithWinget -Step 'Install Python' -WingetId 'Python.Python.3.11' -FriendlyName 'Python 3.11'
        if ($installed) {
            $env:Path = [System.Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path', 'User')
            return Resolve-PythonCommand
        }

        Fail-Step -Step 'Python Setup' -Message 'Python is required but was not found or installed automatically.' -LikelyCauses @(
            'Python is not installed.',
            'Python is installed but not on PATH.',
            'winget is unavailable or blocked by policy.'
        ) -NextActions @(
            'Install Python 3.11+ from https://www.python.org/downloads/windows/ and check "Add Python to PATH".',
            'Then re-run this script in a new PowerShell window.'
        )
    }

    # Pick the first working candidate
    return [PSCustomObject]@{ Exe = $pyCandidates[0][0]; PrefixArgs = $pyCandidates[0][1] }
}

function Ensure-Venv {
    param(
        [Parameter(Mandatory=$true)]$PythonCommand,
        [Parameter(Mandatory=$true)][string]$RepoRoot
    )

    Write-Section 'Preparing Python Virtual Environment'

    $venvPath = Join-Path $RepoRoot '.venv'
    $venvPython = Join-Path $venvPath 'Scripts\python.exe'

    $needsRecreate = $false
    if (Test-Path $venvPython) {
        Write-Info 'Existing virtual environment detected. Validating it...'
        $probe = Invoke-LoggedCommand -Step 'Validate venv' -FilePath $venvPython -Arguments @('-c', 'import sys; print(sys.version)') -AllowFailure
        if ($probe.ExitCode -ne 0) {
            Write-Warn 'Existing .venv appears unhealthy. It will be archived and recreated.'
            $needsRecreate = $true
        }
    } else {
        $needsRecreate = $true
    }

    if ($needsRecreate) {
        if (Test-Path $venvPath) {
            $archiveName = '.venv_stale_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
            $archivePath = Join-Path $RepoRoot $archiveName
            Write-Warn "Archiving stale virtual environment to: $archivePath"
            Move-Item -Path $venvPath -Destination $archivePath -Force -ErrorAction SilentlyContinue
        }

        $args = @()
        if ($PythonCommand.PrefixArgs.Count -gt 0) { $args += $PythonCommand.PrefixArgs }
        $args += @('-m', 'venv', '.venv')
        Invoke-LoggedCommand -Step 'Create venv' -FilePath $PythonCommand.Exe -Arguments $args -WorkingDirectory $RepoRoot | Out-Null
    }

    if (-not (Test-Path $venvPython)) {
        Fail-Step -Step 'Prepare Python Virtual Environment' -Message 'Expected venv python executable not found after creation.' -NextActions @(
            'Delete .venv manually if locked and re-run script.',
            'Ensure antivirus is not blocking Scripts\python.exe creation.'
        )
    }

    # Upgrade packaging tools in venv
    Invoke-LoggedCommand -Step 'Upgrade pip/setuptools/wheel' -FilePath $venvPython -Arguments @('-m', 'pip', 'install', '--upgrade', 'pip', 'setuptools', 'wheel') -WorkingDirectory $RepoRoot | Out-Null
    Write-Ok 'Virtual environment is ready.'

    return [PSCustomObject]@{ VenvPath = $venvPath; VenvPython = $venvPython }
}

function Install-BackendDependencies {
    param(
        [Parameter(Mandatory=$true)][string]$VenvPython,
        [Parameter(Mandatory=$true)][string]$RepoRoot
    )

    Write-Section 'Installing Backend Dependencies'

    $installWeb = Invoke-LoggedCommand -Step 'pip install backend (editable + web extras)' -FilePath $VenvPython -Arguments @('-m', 'pip', 'install', '-e', '.[web]') -WorkingDirectory $RepoRoot -AllowFailure

    if ($installWeb.ExitCode -ne 0) {
        Write-Warn 'Install with [web] extras failed; retrying with base editable install.'
        $installBase = Invoke-LoggedCommand -Step 'pip install backend (editable base)' -FilePath $VenvPython -Arguments @('-m', 'pip', 'install', '-e', '.') -WorkingDirectory $RepoRoot -AllowFailure
        if ($installBase.ExitCode -ne 0) {
            Fail-Step -Step 'Install Backend Dependencies' -Message 'pip install failed for backend.' -Command $installBase.Command -StdOut $installBase.StdOut -StdErr $installBase.StdErr -LikelyCauses @(
                'No internet access for package downloads.',
                'Corporate proxy or SSL inspection is blocking pip.',
                'Python build tools are missing for a compiled dependency.',
                'A stale/broken virtual environment is interfering.'
            ) -NextActions @(
                'Try re-running script in an elevated PowerShell.',
                'If needed, install Visual C++ Build Tools (Desktop development with C++).',
                'Delete archived .venv_stale_* folders and retry if disk space is low.'
            )
        }
    }

    $verify = Invoke-LoggedCommand -Step 'Verify backend import' -FilePath $VenvPython -Arguments @('-c', "import novelwriter, fastapi; print('backend-import-ok')") -WorkingDirectory $RepoRoot -AllowFailure
    if ($verify.ExitCode -ne 0) {
        Fail-Step -Step 'Verify Backend Install' -Message 'Backend import verification failed after pip install.' -Command $verify.Command -StdOut $verify.StdOut -StdErr $verify.StdErr
    }

    Write-Ok 'Backend dependencies installed and verified.'
}

function Ensure-NodeAndNpm {
    Write-Section 'Checking Node.js and npm'

    $nodeOk = $false
    $npmOk = $false

    if (Test-CommandExists -Name 'node') {
        $nodeVer = Invoke-LoggedCommand -Step 'Node Version Check' -FilePath 'node' -Arguments @('--version') -AllowFailure
        if ($nodeVer.ExitCode -eq 0) {
            Write-Ok "Node version: $($nodeVer.StdOut.Trim())"
            $nodeOk = $true
        }
    }

    if (Test-CommandExists -Name 'npm') {
        $npmVer = Invoke-LoggedCommand -Step 'npm Version Check' -FilePath 'npm' -Arguments @('--version') -AllowFailure
        if ($npmVer.ExitCode -eq 0) {
            Write-Ok "npm version: $($npmVer.StdOut.Trim())"
            $npmOk = $true
        }
    }

    if (-not ($nodeOk -and $npmOk)) {
        Write-Warn 'Node.js and/or npm not found. Attempting winget install for Node.js LTS.'
        $installed = Try-InstallWithWinget -Step 'Install Node.js' -WingetId 'OpenJS.NodeJS.LTS' -FriendlyName 'Node.js LTS'
        if ($installed) {
            $env:Path = [System.Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path', 'User')
            return Ensure-NodeAndNpm
        }

        Fail-Step -Step 'Node Setup' -Message 'Node.js and npm are required but were not found or installed automatically.' -NextActions @(
            'Install Node.js LTS from https://nodejs.org/',
            'Close and reopen PowerShell after install, then re-run this script.'
        )
    }

    Write-Ok 'Node.js and npm are ready.'
}

function Install-FrontendDependencies {
    param([Parameter(Mandatory=$true)][string]$RepoRoot)

    Write-Section 'Installing Frontend Dependencies'

    $frontendDir = Join-Path $RepoRoot 'frontend'
    $lockFile = Join-Path $frontendDir 'package-lock.json'
    $nodeModules = Join-Path $frontendDir 'node_modules'

    $usedCi = $false
    if (Test-Path $lockFile) {
        $ci = Invoke-LoggedCommand -Step 'npm ci' -FilePath 'npm' -Arguments @('ci') -WorkingDirectory $frontendDir -AllowFailure
        if ($ci.ExitCode -eq 0) {
            $usedCi = $true
            Write-Ok 'npm ci completed successfully.'
        } else {
            Write-Warn 'npm ci failed. Attempting a safe recovery flow.'

            if (Test-Path $nodeModules) {
                $archive = Join-Path $frontendDir ("node_modules_stale_{0}" -f (Get-Date -Format 'yyyyMMdd_HHmmss'))
                Write-Warn "Archiving stale node_modules to: $archive"
                Move-Item -Path $nodeModules -Destination $archive -Force -ErrorAction SilentlyContinue
            }

            $install = Invoke-LoggedCommand -Step 'npm install fallback' -FilePath 'npm' -Arguments @('install') -WorkingDirectory $frontendDir -AllowFailure
            if ($install.ExitCode -ne 0) {
                Fail-Step -Step 'Install Frontend Dependencies' -Message 'Both npm ci and npm install failed.' -Command $install.Command -StdOut $install.StdOut -StdErr $install.StdErr -LikelyCauses @(
                    'Network/proxy/SSL issues prevented npm downloads.',
                    'A locked file under frontend/node_modules blocked install.',
                    'Corrupt npm cache or package-lock mismatch.',
                    'Antivirus interrupted file operations.'
                ) -NextActions @(
                    'Close editors/terminals that may lock files in frontend/node_modules.',
                    'Run npm cache verify (or npm cache clean --force) and retry.',
                    'Retry on a stable internet connection.'
                )
            }
        }
    } else {
        Write-Warn 'package-lock.json not found. Using npm install.'
        $install = Invoke-LoggedCommand -Step 'npm install' -FilePath 'npm' -Arguments @('install') -WorkingDirectory $frontendDir -AllowFailure
        if ($install.ExitCode -ne 0) {
            Fail-Step -Step 'Install Frontend Dependencies' -Message 'npm install failed and no lockfile was available for npm ci.' -Command $install.Command -StdOut $install.StdOut -StdErr $install.StdErr
        }
    }

    if (-not (Test-Path (Join-Path $frontendDir 'node_modules'))) {
        Fail-Step -Step 'Verify Frontend Dependencies' -Message 'node_modules folder not found after npm install step.'
    }

    if ($usedCi) {
        Write-Ok 'Frontend dependencies installed using npm ci.'
    } else {
        Write-Ok 'Frontend dependencies installed using npm install fallback.'
    }
}

function Test-AndReportPort {
    param(
        [Parameter(Mandatory=$true)][int]$Port,
        [Parameter(Mandatory=$true)][string]$ServiceName
    )

    $info = Get-ListeningProcessInfo -Port $Port
    if ($info.InUse) {
        Write-Warn "$ServiceName port $Port is already in use by PID $($info.PID) ($($info.ProcessName))."
        Write-Warn "If this is an old/broken process, close it in Task Manager and rerun this script."
        return $false
    }

    Write-Ok "$ServiceName port $Port is available."
    return $true
}

function Launch-Backend {
    param(
        [Parameter(Mandatory=$true)][string]$RepoRoot,
        [Parameter(Mandatory=$true)][string]$VenvPython,
        [Parameter(Mandatory=$true)][int]$Port
    )

    Write-Section 'Launching Backend'

    if (-not (Test-AndReportPort -Port $Port -ServiceName 'Backend')) {
        Fail-Step -Step 'Launch Backend' -Message "Cannot launch backend because port $Port is already occupied."
    }

    $backendCmd = "& '$VenvPython' -m novelwriter.cli serve --host 127.0.0.1 --port $Port"
    $process = Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoExit', '-ExecutionPolicy', 'Bypass', '-Command', $backendCmd) -WorkingDirectory $RepoRoot -PassThru
    Start-Sleep -Seconds 2

    $recheck = Get-ListeningProcessInfo -Port $Port
    if (-not $recheck.InUse) {
        Write-Warn 'Backend process started, but port is not listening yet. It may still be booting or may have errored in its window.'
        Write-Warn "Check the backend window (PID $($process.Id)) for details."
    } else {
        Write-Ok "Backend appears up on http://127.0.0.1:$Port"
    }

    return $process
}

function Launch-Frontend {
    param(
        [Parameter(Mandatory=$true)][string]$RepoRoot,
        [Parameter(Mandatory=$true)][int]$Port
    )

    Write-Section 'Launching Frontend'

    if (-not (Test-AndReportPort -Port $Port -ServiceName 'Frontend')) {
        Write-Warn "Frontend default port $Port is occupied. Vite may auto-pick another port."
    }

    $frontendDir = Join-Path $RepoRoot 'frontend'
    $frontendCmd = "cd '$frontendDir'; npm run dev -- --host 127.0.0.1 --port $Port"
    $proc = Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoExit', '-ExecutionPolicy', 'Bypass', '-Command', $frontendCmd) -WorkingDirectory $frontendDir -PassThru

    Write-Ok "Frontend process started in a new window (PID $($proc.Id))."
    Write-Info 'If Vite reports a different port, use the URL printed in that frontend window.'

    return $proc
}

# -----------------------------
# Main execution
# -----------------------------

try {
    Write-Section 'NovelWriter Setup and Launch (Windows)'
    Write-Info 'This script is intentionally verbose and defensive.'
    Write-Info 'It will try to recover from common local machine issues.'

    Test-ExecutionPolicyReadiness
    $repoRoot = Resolve-RepoRoot

    $script:Step = 'python setup'
    $py = Resolve-PythonCommand
    $venv = Ensure-Venv -PythonCommand $py -RepoRoot $repoRoot
    Install-BackendDependencies -VenvPython $venv.VenvPython -RepoRoot $repoRoot

    $script:Step = 'node setup'
    Ensure-NodeAndNpm
    Install-FrontendDependencies -RepoRoot $repoRoot

    $script:Step = 'launch services'
    $backendProc = Launch-Backend -RepoRoot $repoRoot -VenvPython $venv.VenvPython -Port $BackendPort
    $frontendProc = Launch-Frontend -RepoRoot $repoRoot -Port $FrontendPort

    Write-Section 'Final Status'
    $backendUrl = "http://127.0.0.1:$BackendPort"
    $frontendUrl = "http://127.0.0.1:$FrontendPort"

    Write-Ok 'Setup completed.'
    Write-Host "Backend URL:  $backendUrl" -ForegroundColor Green
    Write-Host "Frontend URL: $frontendUrl" -ForegroundColor Green
    Write-Info "Backend process PID:  $($backendProc.Id)"
    Write-Info "Frontend process PID: $($frontendProc.Id)"

    Write-Host ''
    Write-Host 'If frontend does not load at the URL above, check the frontend window for the exact Vite URL.' -ForegroundColor Yellow
    Write-Host 'If backend fails, inspect the backend PowerShell window for stack traces.' -ForegroundColor Yellow

    if (-not $SkipBrowserOpen) {
        Write-Info 'Attempting to open frontend URL in your default browser...'
        Start-Process $frontendUrl -ErrorAction SilentlyContinue | Out-Null
    }

    if ($PauseOnSuccess) {
        Pause-BeforeExit -Message 'Setup succeeded. Press Enter to close this setup window.'
    }
}
catch {
    Fail-Step -Step $script:Step -Message $_.Exception.Message -LikelyCauses @(
        'Unexpected runtime exception in the setup script.',
        'Environment mismatch or missing permission.',
        'A dependent process exited unexpectedly.'
    ) -NextActions @(
        'Read the diagnostics above carefully.',
        'Re-run this script in a fresh PowerShell window.',
        'If issue persists, share the full console output with support.'
    )
}
