param([switch]$CheckOnly)
$ErrorActionPreference='Stop'
$root=if($env:PHMI_ROOT){$env:PHMI_ROOT}else{$PSScriptRoot}
function Get-PackageDigest([string]$Path) {
    $stream=[IO.File]::OpenRead($Path)
    $sha=[Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','') }
    finally { $stream.Dispose(); $sha.Dispose() }
}
$manifest=Join-Path $root 'licenses\files.txt'
$expected='E96EC8B83F5767FC6A0D0900C3EA9F25087B7BCA5372038029245F73EF97EE52'
if((Get-PackageDigest $manifest) -ne $expected){throw '校验清单不匹配，请重新解压完整免安装包。'}
$lock=New-Object System.Threading.Mutex($false,'Local\ProcessHMI-V21-False')
$held=$false
try {
    try {$held=$lock.WaitOne(0)} catch [System.Threading.AbandonedMutexException] {$held=$true}
    if(!$held){throw '博图 MCP 已在运行，请勿重复启动。'}
    $dir=Join-Path $env:LOCALAPPDATA ('ProcessHMI-TIA-V21\portable-'+$expected.Substring(0,12))
    $target=$dir
    if(![IO.Directory]::Exists($dir)){
        $target=$dir+'.stage-'+[guid]::NewGuid().ToString('N')
        Write-Host '首次启动，正在复制服务端到虚拟机本地，请稍候。'
    }
    foreach($row in Get-Content -LiteralPath $manifest -Encoding UTF8){
        $hash,$name,$origin=$row -split '  ',3
        $file=Join-Path $target $name
        if($target -ne $dir){
            [void][IO.Directory]::CreateDirectory((Split-Path $file))
            Copy-Item -LiteralPath (Join-Path (Join-Path $root 'server') $name) -Destination $file
        }
        if((Get-PackageDigest $file) -ne $hash){throw "文件校验失败：$name"}
    }
    if($target -ne $dir){[IO.Directory]::Move($target,$dir)}
    $guest=Join-Path $dir 'guest-9eaf82b943a9.ps1'
    if(![IO.File]::Exists($guest)){
        Copy-Item -LiteralPath (Join-Path $root 'guest.ps1') -Destination $guest
    }
    if((Get-PackageDigest $guest) -ne '9eaf82b943a9ffd166373fb2ead2fbb6f3eebb198c8eafa41887eccf47b9a9e1'){throw '中继脚本校验失败，请检查版本。'}
    $sessions=Join-Path $root 'sessions'
    [void][IO.Directory]::CreateDirectory($sessions)
    $project=$env:TIA_MCP_PROJECT_PATH
    $pf=Join-Path $root 'project.txt'
    if(!$project -and [IO.File]::Exists($pf)){$project=([string](Get-Content -LiteralPath $pf -Encoding UTF8 -TotalCount 1)).Trim()}
    if(!$project){
        $auto=Get-ChildItem -LiteralPath (Join-Path $env:USERPROFILE 'Documents\Automation') -Filter *.ap21 -File -Recurse -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if($auto){$project=$auto.FullName}
    }
    if($project){
        if(![IO.File]::Exists($project) -or [IO.Path]::GetExtension($project) -ne '.ap21'){throw "找不到指定工程，请检查 project.txt 或环境变量：$project"}
        $env:TIA_MCP_PROJECT_PATH=$project
        Write-Host "目标工程（请核对）：$project"
    }else{Write-Host '尚未指定工程，连接后请先核对博图中打开的工程。'}
    if($CheckOnly){return}
    Write-Host '博图 MCP 读写模式。请保持窗口打开，按 Ctrl+C 停止。' -ForegroundColor Yellow
    & $guest -Server (Join-Path $dir 'TiaMcpServer.exe') -Sessions $sessions -ReadWrite
}finally{
    if($held){$lock.ReleaseMutex()}
    $lock.Dispose()
}
