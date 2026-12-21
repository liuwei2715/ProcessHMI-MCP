param([string]$Sessions)
$ErrorActionPreference = 'Stop'
if (!$Sessions) {
    $Sessions = (Read-Host 'Enter the dedicated shared folder path in this VM').Trim('"')
}
$server = Join-Path $PSScriptRoot 'server'
& "$PSScriptRoot\Check-Server.ps1" -Directory $server
Write-Host 'Starting read-only relay. Keep this window open. Press Ctrl+C to stop.'
& "$PSScriptRoot\guest.ps1" -Sessions $Sessions -Server (Join-Path $server 'TiaMcpServer.exe')
