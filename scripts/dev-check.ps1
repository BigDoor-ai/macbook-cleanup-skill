$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root
$env:PYTHONPATH = Join-Path $Root 'src'
python -m compileall -q src tests
python -m unittest discover -s tests -v
$env:WORKSTATION_CLEANUP_TEST_PLATFORM = 'Windows'
$env:WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE = '1'
$env:WINDOWS_CLEANUP_TEST_PLATFORM = 'Windows'
python -m workstation_cleanup detect --json | Out-Null
python -m workstation_cleanup --version
Write-Host 'All Windows checks passed. No cleanup action was executed.'
