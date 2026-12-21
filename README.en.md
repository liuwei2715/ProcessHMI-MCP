# ProcessHMI-MCP source preview

[Windows x64 portable preview](https://github.com/liuwei2715/ProcessHMI-MCP/releases/download/v0.1.0-beta.3/ProcessHMI-MCP-win-x64.zip) · [Build notes](BUILD-NOTES.md) · [中文](README.md)

Extract the portable ZIP into a dedicated trusted VMware shared folder. Run client.py on the host without arguments. In the VM, double-click 启动博图MCP.cmd for **read-write** access. Both use the sessions folder beside the scripts. The launcher checks TIA_MCP_PROJECT_PATH, project.txt and then the most recently modified .ap21 under Documents/Automation. Verify the target before editing. For read-only use, run Start-ReadOnly.cmd instead and supply the same sessions path. Never share this directory with untrusted users or connect production equipment.

This extension connects a Python 3 stdio client to a TIA Portal V21 server in a Windows VM through a trusted VMware shared folder. See [README.md](README.md) for exact commands and configuration.

With a trusted self-contained Windows x64 server, run `.\Check-Server.ps1 -Directory C:\TIA` in the VM and skip to step 2. No SDK is needed. This checks key files and runtime metadata only.

For an optional source build, use Git and the SDK specified by upstream global.json. Run `.\Build-Server.ps1` and copy the entire generated server directory into the VM. The script uses upstream reference stubs at compile time. Real Openness is required at runtime. Use -PrepareOnly to check out and patch without an SDK, and -Source to specify a local upstream Git repository. Only preparation has been tested.

1. Apply dynamic-widget.patch to Birger90/tia-portal-mcp-server at commit 072c918128ec458a850b43e06a9fa1465ff8d31f. Follow upstream build instructions with the required .NET 10 SDK. Deploy the server and workers together in the VM with Openness enabled.
2. Run guest.ps1 in the VM with -Sessions pointing to a dedicated shared directory and -Server pointing to the executable. Use one relay per directory. The default is read-only.
3. Configure your MCP client to launch client.py with the host path to that directory. Check tools/list and get_project_status.
4. For isolated test copies only, restart the relay with -EditProject pointing to an existing .ap21 file. This enables upstream write capabilities beyond HMI editing. Anyone with write access to the folder can submit requests. Keep production equipment disconnected.

The adapter exposes hmi_dynamic_layout and hmi_widget_bindings when hmi_write is available. The patched schema also enables hmi_create_widget. Import the corresponding ProcessHMI V1.0 assets separately. Preview with dryRun=true before writing. Verify changes before saving.

Run python -m unittest -v. A fresh build and live VM validation remain pending. The upstream AGPL-3.0 license is included. Source license: AGPL-3.0-only. See LICENSE-MIT and THIRD_PARTY_NOTICES.md for upstream credits. Widget and parameter names identify compatible interfaces. No graphics library is included.
