param(
  [ValidateSet('codex','claude','custom')] [string]$Agent = 'codex',
  [string]$Target,
  [switch]$Copy,
  [switch]$Force
)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
if (-not $Target) {
  if ($Agent -eq 'codex') { $Target = Join-Path $HOME '.agents\skills' }
  elseif ($Agent -eq 'claude') { $Target = Join-Path $HOME '.claude\skills' }
  else { throw 'Provide -Target for a custom agent.' }
}
New-Item -ItemType Directory -Force -Path $Target | Out-Null
$Destination = Join-Path $Target 'developer-workstation-cleanup-skill'
if (Test-Path $Destination) {
  if (-not $Force) { throw "Destination already exists: $Destination" }
  Remove-Item -Recurse -Force $Destination
}
if ($Copy) { Copy-Item -Recurse -Force $Root $Destination }
else { New-Item -ItemType Junction -Path $Destination -Target $Root | Out-Null }
Write-Host "Installed at $Destination"
Write-Host "Detect OS with: $Destination\bin\workstation-cleanup.ps1 detect"
Write-Host "Audit with: $Destination\bin\workstation-cleanup.ps1 scan --profile audit"
