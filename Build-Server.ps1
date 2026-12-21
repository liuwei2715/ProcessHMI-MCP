param(
    [string]$Source = 'https://github.com/Birger90/tia-portal-mcp-server.git',
    [switch]$PrepareOnly
)
$ErrorActionPreference = 'Stop'
$revision = '072c918128ec458a850b43e06a9fa1465ff8d31f'
$work = Join-Path $PSScriptRoot ('build\' + [guid]::NewGuid().ToString('N'))
$src = Join-Path $work 'source'
$out = Join-Path $work 'server'
New-Item -ItemType Directory -Path $work | Out-Null
git clone --no-checkout --no-local -- $Source $src
if ($LASTEXITCODE) { throw 'Clone failed' }
Push-Location $src
try {
    git checkout --detach $revision
    if ($LASTEXITCODE) { throw 'Cannot check out pinned revision' }
    git apply --check "$PSScriptRoot\dynamic-widget.patch"
    if ($LASTEXITCODE) { throw 'Patch check failed' }
    git apply "$PSScriptRoot\dynamic-widget.patch"
    if ($LASTEXITCODE) { throw 'Patch failed' }
    Write-Output "Patched source: $src"
    if ($PrepareOnly) { return }
    dotnet publish TiaMcpServer/TiaMcpServer.csproj -c Release -r win-x64 --self-contained true -m:1 -p:UseTiaPortalReferenceStubs=true -o $out
    if ($LASTEXITCODE) { throw 'Publish failed. Check .NET SDK and NuGet access.' }
    & "$PSScriptRoot\Check-Server.ps1" -Directory $out
    Write-Output "Server: $out"
} finally { Pop-Location }
