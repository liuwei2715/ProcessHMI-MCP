# Windows x64 portable preview · v0.1.0-beta.3

## Source and provenance

This release packages an existing build. It is not a clean rebuild. The portable archive includes the source tree in upstream-072c918.zip from [Birger90/tia-portal-mcp-server](https://github.com/Birger90/tia-portal-mcp-server/tree/072c918128ec458a850b43e06a9fa1465ff8d31f), the seven-file dynamic-widget.patch, and the bridge scripts. The upstream ref directory contains compile-time stubs. TIA Portal, Openness installations, user projects and the ProcessHMI graphics library are excluded.

The server, Openness worker and their contract assemblies use the patched source. The PLCSIM worker and password manager use the original upstream source including their local contract assemblies. For the eight managed outputs, the original portable PDB identifiers matched the binaries. All non-generated source document checksums matched the respective trees. This check does not establish a bit-for-bit reproducible build. Private symbol paths in four unsigned application assemblies were shortened to PDB filenames with Prepare-SymbolPaths.ps1 on the staging copy. No debug symbols are distributed.

## Build from source

Use Windows x64, Git, .NET 10 SDK compatible with global.json, .NET Framework 4.8 targeting pack and NuGet access. Extract upstream-072c918.zip to an empty directory. From that directory, with the bridge files one level above, run:

~~~powershell
git init
dotnet publish TiaMcpServer/TiaMcpServer.csproj -c Release -r win-x64 --self-contained true -m:1 -p:UseTiaPortalReferenceStubs=true -o ../base-server
git apply --whitespace=nowarn ../dynamic-widget.patch
dotnet publish TiaMcpServer/TiaMcpServer.csproj -c Release -r win-x64 --self-contained true -m:1 -p:UseTiaPortalReferenceStubs=true -o ../server
~~~

Use the base-server versions of password-manager and plcsim-worker in the assembled distribution. Exclude PDBs and use PowerShell 7 to run Prepare-SymbolPaths.ps1 on the unsigned staging copy only. Build-Server.ps1 is a simpler online alternative that applies the patch before building all components.

## Dependencies and limits

See LICENSE, LICENSE-MIT and THIRD_PARTY_NOTICES.md. The portable archive includes licenses/files.txt with SHA-256 and NuGet provenance. 244 dependency files matched their original package contents. Microsoft .NET runtime and libraries use the MIT terms included with the runtime. The MCP C# SDK (© Model Context Protocol a Series of LF Projects, LLC) includes Apache-2.0 and MIT notices. MimeMapping, Newtonsoft.Json and Siemens.Simatic.S7.Webserver.API notices are included separately.

Use only a dedicated shared directory accessible to trusted users. The Chinese one-click launcher enables read-write access. Start-ReadOnly.cmd remains read-only. Start-Portal.ps1 checks the bundled licenses/files.txt digest before staging the server. When packaging a custom build, regenerate this list and its SHA-256 constant for your own binaries. Treat any process with write access to this directory as a potential MCP client. No live engineering writes were tested for this release.
