# ProcessHMI-MCP

**[下载 Windows x64 免安装预览版](https://github.com/liuwei2715/ProcessHMI-MCP/releases/download/v0.1.0-beta.2/ProcessHMI-MCP-win-x64.zip)** · [中文快速开始](QUICKSTART.md) · [English](README.en.md)

## 平时怎么用？

**已经配好“启动博图MCP”快捷方式？** 在虚拟机里打开要看的博图工程，双击 **启动博图MCP**，黑窗口别关。回到自己电脑，直接对 Codex 说：

> 帮我看看博图现在打开的是哪个工程，里面有哪些 PLC 和触摸屏？只看，不要改。

窗口还在正常运行，就不用再点一次。换个对话也不用重新配置。先核对工程名，再让 Codex 继续操作。

**刚下载，找不到这个快捷方式？** Beta 2 压缩包里自带的是只读启动器 `Start-ReadOnly.cmd`，直接双击会让你输入共享路径。[第一次安装看这里](QUICKSTART.md#setup)。已经能连上了，可以[把路径存进桌面快捷方式](QUICKSTART.md#shortcut)，以后双击就行。

---

## 技术说明

本项目通过 VMware 共享文件夹连接宿主机与虚拟机中的 TIA Portal V21，提供 WinCC Unified 扩展补丁。虚拟机需要 Openness。免安装包内置 .NET 10 运行时，GitHub 自动生成的源码包不含服务端。打包来源和验证范围见 [构建说明](BUILD-NOTES.md)。

## 已有完整服务端

已有可信的 Windows x64 自包含增强版时，宿主机无需安装 .NET SDK。将完整服务端目录保留在虚拟机本地，运行以下命令检查关键文件和内置运行时，然后直接执行下文第 3、4 步。检查不启动服务端，不验证文件来源或博图连接。

~~~powershell
.\Check-Server.ps1 -Directory 'C:\TIA'
~~~

## 可选的源码构建

在 Windows 上安装 Git 和上游 global.json 指定的 .NET 10 SDK 后，运行下列脚本。脚本使用上游编译参考程序集，输出到独立的 build 子目录。将输出的整个 server 目录复制到虚拟机，运行时仍需要真实的博图 V21 Openness。仅准备源码时使用 -PrepareOnly，无需 SDK。已有本地上游 Git 仓库时可加 -Source 指定其路径。

~~~powershell
.\Build-Server.ps1
~~~

脚本代替下文第 1、2 步的源码检出、打补丁和构建。当前仅验证了源码准备阶段，完整发布仍待验证。

## 手动构建与连接

1. 在独立目录检出 [Birger90/tia-portal-mcp-server](https://github.com/Birger90/tia-portal-mcp-server/tree/072c918128ec458a850b43e06a9fa1465ff8d31f) 的下列版本。需要与上游 global.json 匹配的 .NET 10 SDK。以下示例假设两个项目目录相邻。

~~~powershell
git clone https://github.com/Birger90/tia-portal-mcp-server.git
cd tia-portal-mcp-server
git checkout --detach 072c918128ec458a850b43e06a9fa1465ff8d31f
git apply --check ../ProcessHMI-MCP/dynamic-widget.patch
git apply ../ProcessHMI-MCP/dynamic-widget.patch
~~~

2. 按上游说明构建并在虚拟机部署完整服务端和 worker。只读桥接可先使用未打补丁的上游服务端。自定义部件需事先将对应的 ProcessHMI V1.0 图形导入工程。本包不含图形、工程或西门子软件。
3. 创建仅供可信用户访问的空共享目录。将 guest.ps1 放在虚拟机本地，在虚拟机运行以下命令并保留窗口。请替换示例路径。

~~~powershell
.\guest.ps1 -Sessions '\\vmware-host\Shared Folders\McpSessions' -Server 'C:\TIA\TiaMcpServer.exe'
~~~

4. 在宿主机 MCP 客户端配置 stdio 命令。最后一个参数指向同一个共享目录的宿主机路径。

~~~json
{"command":"python","args":["C:\\ProcessHMI-MCP\\client.py","D:\\McpSessions"]}
~~~

先检查 tools/list 和 get_project_status。默认只读。需要编辑时，关闭旧桥接，在隔离的工程副本上测试，启动时追加参数 `-EditProject 'C:\Demo\Demo.ap21'`。该模式开放上游读写工具，权限超出 HMI 编辑范围。共享目录内的请求没有独立身份验证，任何能写入该目录的进程都可能调用服务端。不要连接生产设备。每个目录只运行一个桥接实例。

## 扩展

- hmi_create_widget 在支持 containedTypeValue 的服务端创建已导入的部件，默认预览。
- hmi_dynamic_layout 设置位置、大小和可见性动态绑定。
- hmi_widget_bindings 设置部件参数绑定。

三项扩展均转发到 hmi_write。只读连接不显示这些扩展。先用 dryRun=true 检查操作，再决定是否写入。写入后读回核对，保存需单独处理。

运行 `python -m unittest -v` 检查客户端。已在本机验证补丁应用与撤销、17 个部件类型的请求转换及模拟只读通信。尚未在独立虚拟机完成本版构建与工程读写验证。

## 来源和许可

补丁修改上游 7 个 C# 文件，增加自定义部件类型传递。保留上游 AGPL-3.0 许可文本，见 LICENSE。本仓库按 AGPL-3.0-only 提供源码。上游署名见 [LICENSE-MIT](LICENSE-MIT) 和 [第三方说明](THIRD_PARTY_NOTICES.md)。客户端使用部件类型和参数名称与 ProcessHMI V1.0 互操作，图形库需自行取得。
