param(
    [Parameter(Mandatory)][string]$Sessions,
    [Parameter(Mandatory)][string]$Server,
    [string]$EditProject, [switch]$ReadWrite
)
$ErrorActionPreference = 'Stop'
$sessions = (Resolve-Path -LiteralPath $Sessions).ProviderPath
if (![IO.Directory]::Exists($sessions)) { throw 'VMware shared session folder is unavailable' }
$probe = Join-Path $sessions ('probe-' + [guid]::NewGuid().ToString('N'))
try {
    [IO.Directory]::CreateDirectory($probe) | Out-Null
    [IO.File]::WriteAllText("$probe\test.tmp", 'ok')
    [IO.File]::Move("$probe\test.tmp", "$probe\test.ok")
    [IO.File]::Delete("$probe\test.ok")
    [IO.Directory]::Delete($probe)
} catch {
    throw "Cannot create, rename or delete session files under $sessions. Check VMware sharing and Windows permissions. $($_.Exception.Message)"
}
$exe = (Resolve-Path -LiteralPath $Server).ProviderPath
$serverArgs = if ($ReadWrite) { "--access-mode read-write" } else { "--access-mode read-only" }
if ($PSBoundParameters.ContainsKey('EditProject')) {
    $project = Get-Item -LiteralPath $EditProject
    if ($project.PSIsContainer -or $project.Extension -ne '.ap21') { throw 'Expected a V21 project file' }
    $serverArgs = '--access-mode read-write --project "' + $project.FullName + '"'
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
if (!(Test-Path -LiteralPath $exe)) { throw "Missing $exe" }
$active = @{}
while ($true) {
    foreach ($dir in [IO.Directory]::GetDirectories($sessions)) {
        if ([IO.Path]::GetFileName($dir) -notmatch '^[a-f0-9]{32}$') { continue }
        if (!$active.ContainsKey($dir)) {
            if ([IO.File]::Exists("$dir\ready") -or ![IO.File]::Exists("$dir\host.live")) { continue }
            if (([datetime]::UtcNow - [IO.File]::GetLastWriteTimeUtc("$dir\host.live")).TotalSeconds -gt 30) { continue }
            $info = New-Object Diagnostics.ProcessStartInfo
            $info.FileName = $exe
            $info.WorkingDirectory = Split-Path $exe
            $info.Arguments = $serverArgs
            $info.UseShellExecute = $false
            $info.CreateNoWindow = $true
            $info.RedirectStandardInput = $true
            $info.RedirectStandardOutput = $true
            $info.StandardOutputEncoding = $utf8
            $proc = [Diagnostics.Process]::Start($info)
            $active[$dir] = @{ proc=$proc; read=$proc.StandardOutput.ReadLineAsync(); incoming=0; outgoing=0; eof=$false }
            [IO.File]::WriteAllText("$dir\ready", '')
        }
        $s = $active[$dir]
        $inputFile = "$dir\in-$($s.incoming)"
        if (!$s.proc.HasExited -and [IO.File]::Exists($inputFile)) {
            $bytes = [IO.File]::ReadAllBytes($inputFile)
            $s.proc.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
            $s.proc.StandardInput.BaseStream.Flush()
            [IO.File]::Delete($inputFile)
            $s.incoming++
        } elseif (!$s.eof -and ([IO.File]::Exists("$dir\eof") -or ([datetime]::UtcNow - [IO.File]::GetLastWriteTimeUtc("$dir\host.live")).TotalSeconds -gt 90)) {
            $s.proc.StandardInput.Close()
            $s.eof = $true
        }
        while ($s.read.IsCompleted) {
            $line = $s.read.GetAwaiter().GetResult()
            if ($null -eq $line) {
                [IO.File]::WriteAllText("$dir\closed", '')
                $s.proc.Dispose()
                $active.Remove($dir)
                break
            }
            [IO.File]::WriteAllText("$dir\output.tmp", $line, $utf8)
            [IO.File]::Move("$dir\output.tmp", "$dir\out-$($s.outgoing)")
            $s.outgoing++
            $s.read = $s.proc.StandardOutput.ReadLineAsync()
        }
    }
    Start-Sleep -Milliseconds 80
}
