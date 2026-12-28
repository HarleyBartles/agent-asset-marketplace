#Requires -Version 5.1
$ErrorActionPreference = 'Stop'

$RepoRoot = Split-Path -Parent $PSScriptRoot

function Test-Python312 {
    param(
        [Parameter(Mandatory = $true)][string]$Executable,
        [string[]]$PrefixArgs = @()
    )
    & $Executable @PrefixArgs -c 'import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)' 2>$null | Out-Null
    return $LASTEXITCODE -eq 0
}

$python = $null
$pythonArgs = @()
if ((Get-Command py -ErrorAction SilentlyContinue) -and (Test-Python312 'py' @('-3.12'))) {
    $python = 'py'
    $pythonArgs = @('-3.12')
} else {
    foreach ($candidate in @('python3.12', 'python3', 'python')) {
        if ((Get-Command $candidate -ErrorAction SilentlyContinue) -and (Test-Python312 $candidate)) {
            $python = $candidate
            $pythonArgs = @()
            break
        }
    }
}

if (-not $python) {
    throw 'Python 3.12 is required; install it or use tools/run.py install-deps --apply with a Python 3.12 interpreter'
}

& $python @($pythonArgs + "$RepoRoot/tools/run.py") @args
exit $LASTEXITCODE
