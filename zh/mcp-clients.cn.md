# 在 AI 客户端中使用 TAFFISH MCP

[English](../en/mcp-clients.en.md) | [中文](mcp-clients.cn.md)

本页说明如何为 TAFFISH 0.13.2 注册本机**只读连接**。免注册方式见[随包 Skill](agent-skill.cn.md)，管理操作和逐项批准执行见 [MCP 模式](taffish-mcp.cn.md)。旧版：[0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/mcp-clients.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/mcp-clients.cn.md)。

## 目录

[准备](#前置条件) · [Codex](#codex) · [Claude Code](#claude-code) · [Cursor](#cursor) · [Cline](#cline) · [验证](#验证) · [故障排查](#故障排查)

## 前置条件

在客户端实际启动服务的机器上[安装 TAFFISH](quick-start.cn.md#install)，然后在**那台机器**检查命令。远程开发时它可能与桌面端不是同一台。

```sh
taf --version
taffish --version
taffish-mcp --version
command -v taffish-mcp
```

请把下文的 `/absolute/path/taffish-mcp` 换成核实过的绝对路径。每条连接选**一种**方式，合并到已有配置，并让服务从目标项目目录启动。自定义安装时，个人范围的 `TAFFISH_USER_HOME` 或共享范围的 `TAFFISH_SYSTEM_HOME` 和 `TAFFISH_SYSTEM_BIN_DIR` 应与终端一致。路径含中文等非 ASCII 字符时请使用 UTF-8 区域设置。

## 官方配置参考

[stdio](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports) · [Codex](https://developers.openai.com/codex/mcp/) · [Claude Code](https://code.claude.com/docs/en/mcp) · [Cursor](https://cursor.com/cn/guides/coding-agent-mcp#cursor-mcp-1) · [Cline](https://docs.cline.bot/mcp/mcp-overview)

以所安装客户端的文档为准。下例启动本机 stdio 子进程。注册服务不会更改 [Skill 启动脚本](agent-skill.cn.md)或它的环境。

## 通用 stdio 配置

使用 `mcpServers` 的客户端可从此 JSON 开始。若编辑器只接收一个服务，取 `taffish_read` 内部的对象。

```json
{
  "mcpServers": {
    "taffish_read": {
      "command": "/absolute/path/taffish-mcp",
      "args": [],
      "env": {"TAFFISH_MCP_MODE": "readonly"}
    }
  }
}
```

## Codex

把以下 TOML 合并到个人 `~/.codex/config.toml` 或当前生效的 Codex 配置。

```toml
[mcp_servers.taffish_read]
command = "/absolute/path/taffish-mcp"
args = []

[mcp_servers.taffish_read.env]
TAFFISH_MCP_MODE = "readonly"
```

## Claude Code

在个人配置中注册。用 `--transport` 将环境变量赋值与服务名隔开。

```sh
claude mcp add --scope user --env TAFFISH_MCP_MODE=readonly --transport stdio taffish_read -- "/absolute/path/taffish-mcp"
claude mcp list
```

## Cursor

按需选择一个配置文件：

- **仅当前项目**：项目根目录下的 `.cursor/mcp.json`。
- **在 Cursor 中打开的所有项目**：个人主目录下的 `~/.cursor/mcp.json`。

新建文件时使用完整的 [JSON 示例](#通用-stdio-配置)。已有配置时，将 `taffish_read` 添加到 `mcpServers` 中，保留其他服务。

## Cline

在 **MCP Servers** 中打开扩展的设置 JSON，合并[同一个示例](#通用-stdio-配置)并保存。另用 CLI 时分别配置。

## 验证

[升级或回退](quick-start.cn.md#migration)时一起更换三个命令，重启每条连接的服务。`taffish_get_version` 返回的 `taffish_mcp`、`taf`、`taffish` 是服务内置版本，请与终端的三条版本输出对照。

1. 重新连接并选中 `taffish_read`，向 `taffish_get_version` 传入 `{"includeIdentity":true}`。查系统安装收据时加上 `"scope":"system"`。核对 `connection.workspace`、`connection.user_home` 与 `connection.system_home`。即使服务装在系统目录，每次查 App 仍默认用 `user`。
2. 核对 `identity.executable`。若有摘要，比较 `identity.startup_sha256`、`identity.disk_sha256` 和 `identity.receipt_mcp_sha256`。`null` 表示未知。若 `startup_file_unchanged` 或 `same_bytes` 为假，重启服务并[核实安装收据](troubleshooting.cn.md#receipt)。
3. 确认 `mode=readonly`、`management_enabled=false` 和 `execution_enabled=false`。在 `tools/list` 中应能找到 `taffish_plan_install`，看不到 `taffish_install_app` 和 `taffish_start_approved_run`。模式缺失或工具不符时先停用这条连接。
4. 请助手用这条连接核对环境和配置路径，不做改动。将 `taffish_check_environment` 和 `taffish_get_config_paths` 的结果与终端对照。

<a id="first-query"></a>

### 试一次离线查询

> 只用 `taffish_read` 查询内置帮助。告诉我如何表示第一个必填位置参数，引用你查到的章节。不要更新索引、安装或运行 App。

让助手用 `taffish_get_help` 查询 `topic=arguments`。采用从 1 开始的编号时，应能找到 `::$1::`。这一步无需安装任何 App，能验证客户端已接入本机帮助。若本机构建没有指定章节，按[主题翻页](taffish-mcp.cn.md#资源)。

想查 App 时，先看该连接提供的工具声明。支持 `compact` 时可以[按用途查找](taffish-mcp.cn.md#find-apps)。遇到旧服务，请省略未声明的字段。

**客户端适配**：上方配置的 `args` 只用于启动服务。读取 [App 规划](taffish-mcp.cn.md#app-values)时，按键核对完整结果中的外层 `status` 和 `executionEligible`。处理[包装器编译](taffish-mcp.cn.md#wrapper-preview)结果时，从 0.13.2 起用 `structuredContent.args` 的数组长度判断参数个数：`[]` 取代旧的 `false`，`[""]` 仍有一项。字段缺失时先查工具错误。

## 故障排查

- **找不到程序**：在客户端实际运行的主机核实路径和执行权限。图形客户端可能使用不同的 `PATH`。
- **模式或工具不符**：核对服务的 `env` 和当前连接。升级或回退后重启该进程。Skill 单独启动的进程继承自己的环境。
- **列表为空** — 检查账户及安装目录。查共享 App 时，在该次查询中传 `"scope":"system"`。只读连接拒绝在工具参数里传入 `userHome` 或 `systemHome`。Linux 上只有版本检查能通过时，见[运行环境排查](troubleshooting.cn.md#linux-runtime)。
- **历史查询被拒绝** — `taffish_list_history` 只读个人历史。系统范围的请求失败后，未经许可不得改查个人记录。详见[查询会透露哪些信息](security-model.cn.md#资料会去哪里)。

## 安全说明

只读 MCP 仍会返回本机信息。检查客户端提交给模型的内容，分别管理终端权限、凭据、客户端批准和 [TAFFISH 权限](security-model.cn.md)。
