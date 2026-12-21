param([Parameter(Mandatory)][string]$Directory)
# PowerShell 7. Run only on the unsigned staging copy before packaging.
$ErrorActionPreference='Stop'
foreach($name in 'TiaMcpServer.dll','TiaMcpServer.Contracts.dll','openness-worker\TiaMcpServer.Contracts.dll','openness-worker\TiaMcpServer.OpennessWorker.exe'){
 $path=(Resolve-Path -LiteralPath (Join-Path $Directory $name)).Path
 $bytes=[IO.File]::ReadAllBytes($path)
 $reader=[System.Reflection.PortableExecutable.PEReader]::new([IO.MemoryStream]::new($bytes))
 try {
    if($reader.PEHeaders.PEHeader.CertificateTableDirectory.Size -or $reader.PEHeaders.CorHeader.StrongNameSignatureDirectory.Size){throw "Signed file: $name"}
    foreach($entry in $reader.ReadDebugDirectory()){
        if($entry.Type -ne 'CodeView'){continue}
        $data=$reader.ReadCodeViewDebugDirectoryData($entry)
        $old=[Text.Encoding]::UTF8.GetBytes($data.Path)
        $short=[Text.Encoding]::UTF8.GetBytes([IO.Path]::GetFileName($data.Path))
        $offset=$entry.DataPointer+24
        if($old.Length -gt ($entry.DataSize-24) -or [Text.Encoding]::UTF8.GetString($bytes,$offset,$old.Length) -ne $data.Path){throw 'Unexpected symbol record'}
        [Array]::Clear($bytes,$offset,$old.Length)
        $short.CopyTo($bytes,$offset)
    }
 } finally { $reader.Dispose() }
 [IO.File]::WriteAllBytes($path,$bytes)
}
