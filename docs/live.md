# Live Blockly and MCP / 实时积木编辑

Tested with ROBO Pro Coding 6.5.4.2165 on Windows. Run the commands below from
the checkout in PowerShell. Use a disposable project. The bridge edits open
workspaces in memory. Save in the app to keep edits. No upload or run command
is exposed. Keep the debugging port on localhost and close the test app afterwards.

## 启动

基础 CLI 不需要额外依赖。实时编辑安装 live 扩展，使用 MCP 时改装 mcp 扩展（Python 3.10+）。

~~~powershell
python -m pip install -e ".[live]"
.\bridge\launch.ps1 -Port 9334
ftg gen motor-run --name LiveFixed --speed 250 --out LiveFixed.ft
~~~

在独立窗口选择“加载项目 → 本地 → 下一步”，打开 LiveFixed.ft，无需连接控制器。
只在本机使用调试端口，测试完关闭独立窗口。若使用其他端口，设置 $env:CDP_PORT 或在 live 后、子命令前加 --port。

## Read, watch and edit / 读写与恢复

~~~powershell
ftg live read
ftg live watch
# Ctrl+C stops watch. Run the following from a second terminal if desired.
ftg live snapshot before.json
$all = ftg live read | ConvertFrom-Json
$main = $all | Where-Object { $_.blocks.type -contains 'motor_set_speed' }
$key = @("--workspace=$($main.id)", "--block=mathNumber00000001", "--field=NUM")
ftg live edit @key --expect=250 --value=320
ftg live restore @key --expect=320 --from before.json
~~~

read returns an array of connected rendered workspaces with IDs, block fields,
parent IDs and XML. watch polls every 400 ms and emits a JSON line on change.
Short intermediate changes can be missed. snapshot creates a new JSON file.
restore copies one saved field back into the same open workspace. Reopening the
project changes workspace IDs. Check the returned after value for normalization.

示例中的块 ID 只适用于上述测试工程。其他工程先读出实际 ID。数字常在子积木的 NUM 或 MOTOR_NUM 字段。
修改前核对当前值，值发生变化时命令拒绝写入。快照保存的是已打开的积木工作区，
恢复只针对同一会话中的一个字段。需要完整备份时在软件中另存 .ft。
编辑后请在软件内检查并保存。当前不支持结构增删、整工程回滚或设备控制。

## MCP stdio

~~~powershell
python -m pip install -e ".[mcp]"
ftg mcp --port 9334
~~~

MCP client configuration example (use the absolute ftg executable path if needed):

~~~json
{"mcpServers":{"ftg":{"command":"ftg","args":["mcp","--port","9334"]}}}
~~~

默认只提供 live_read。仅在需要写入时给 mcp 增加 --allow-edit 启用 live_edit。
该工具接收 workspace、block、field、expect、value 五个字符串。工作区可能包含未保存的代码，
只连接可信客户端。MCP 不提供任意脚本执行或文件读写工具。

## Regression check

Run only with the disposable LiveFixed project above open and idle.
The smoke test edits the speed, checks stale-write rejection and restores it.

~~~powershell
python examples/live_smoke.py 9334
~~~

The adapter uses the 6.5.4 Blockly module ID from bridge/probe_live.js. Check it
again when upgrading the desktop app. An empty read result usually means the
block editor has not opened yet.
