param([Parameter(Mandatory)][string]$Directory)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $Directory).ProviderPath
foreach ($name in @('TiaMcpServer.exe','TiaMcpServer.dll','coreclr.dll','hostfxr.dll',
    'openness-worker\TiaMcpServer.OpennessWorker.exe',
    'plcsim-worker\TiaMcpServer.PlcSimWorker.exe')) {
    if (!(Test-Path -LiteralPath (Join-Path $root $name) -PathType Leaf)) { throw "Missing $name" }
}
$config = Get-Content -LiteralPath (Join-Path $root 'TiaMcpServer.runtimeconfig.json') -Raw | ConvertFrom-Json
$runtime = $config.runtimeOptions.includedFrameworks | Where-Object name -eq 'Microsoft.NETCore.App'
if ($runtime.version -notlike '10.*') { throw 'Expected a self-contained .NET 10 build' }
Write-Output "Server and workers present. Bundled runtime: $($runtime.version)"
