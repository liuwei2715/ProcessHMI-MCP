# ProcessHMI-MCP 免安装版快速开始

免安装预览包使用已有的 Windows x64 服务端，内置 .NET 10.0.16。源码压缩包不含 server 文件夹。请勿把工程或账号信息放入共享目录。

1. 在宿主机创建独立的空目录（如 D:\McpSessions），只允许受信任的用户访问。用 VMware 将它设为可读写共享文件夹，示例共享名为 McpSessions。
2. 将 ProcessHMI-MCP-win-x64.zip 完整解压到虚拟机本地新目录，确认存在 server 子目录。打开博图 V21 和测试工程。双击 Start-ReadOnly.cmd，输入虚拟机内共享路径，如 `\\vmware-host\Shared Folders\McpSessions`，保留窗口。无需覆盖已有 MCP。不要与旧中继共用同一个目录。
3. 在宿主机保存 client.py 并配置 Python 3，参考 README.md 第 4 步设置 MCP 客户端。使用宿主机路径。先请求 tools/list，然后用 bind_project 的 action=list_portals 查看已打开的工程。核对路径后使用 bind_project 绑定目标，再调用 get_project_status。若返回 binding_conflict，先核对启动配置与已打开的工程，切勿强制切换。只读模式不会显示三个 HMI 写入扩展。
4. 结束客户端后，在中继窗口按 Ctrl+C 停止。权限检查失败时，确认两侧都能在专用目录内新建、改名及删除临时文件。不要扩大整个共享盘的访问权限。

本包不含博图、Openness 安装程序或 ProcessHMI 图形库。请仅在隔离的测试环境使用。不能用本机握手结果代替虚拟机工程验证。
