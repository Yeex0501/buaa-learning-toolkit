param([string]$Python = '')
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
if (-not $Python) { $Python = Join-Path $repoRoot '.venv\Scripts\python.exe' }
& $Python (Join-Path $PSScriptRoot 'run_tests.py')
exit $LASTEXITCODE
