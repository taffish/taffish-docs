# Using TAFFISH MCP With AI Clients

[English](mcp-clients.en.md) | [中文](../zh/mcp-clients.cn.md)

Use this page to register a local **read-only** TAFFISH 0.13.2 connection. For help without registration, see the [bundled Skill](agent-skill.en.md). For management or reviewed execution, see [MCP modes](taffish-mcp.en.md). Previous guides: [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/mcp-clients.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/mcp-clients.en.md).

## Table Of Contents

[Preparation](#prerequisites) · [Codex](#codex) · [Claude Code](#claude-code) · [Cursor](#cursor) · [Cline](#cline) · [Verification](#verification) · [Troubleshooting](#troubleshooting)

## Prerequisites

[Install TAFFISH](quick-start.en.md#install) on the machine where the client runs its servers. Check the commands **there** (a remote extension may run on a different machine).

```sh
taf --version
taffish --version
taffish-mcp --version
command -v taffish-mcp
```

Replace `/absolute/path/taffish-mcp` with the verified absolute path. Choose **one** method per connection and merge it into existing settings. Launch the server in the intended project directory. For a custom installation, pass the same `TAFFISH_USER_HOME` or `TAFFISH_SYSTEM_HOME` and `TAFFISH_SYSTEM_BIN_DIR` as in your terminal. Use a UTF-8 locale for paths containing non-ASCII characters.

## Official Configuration References

[stdio](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports) · [Codex](https://developers.openai.com/codex/mcp/) · [Claude Code](https://code.claude.com/docs/en/mcp) · [Cursor](https://cursor.com/guides/coding-agent-mcp#how-to-add-an-mcp-server-in-cursor) · [Cline](https://docs.cline.bot/mcp/mcp-overview)

Use the client documentation for your installed version. These examples launch a local stdio process. Registering it leaves the [Skill launcher](agent-skill.en.md) and its environment unchanged.

## Generic Stdio Configuration

For clients using `mcpServers`, start with this JSON. When the editor asks for just one server, use only the object inside `taffish_read`.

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

Merge the following TOML into your personal `~/.codex/config.toml` or the active Codex configuration.

```toml
[mcp_servers.taffish_read]
command = "/absolute/path/taffish-mcp"
args = []

[mcp_servers.taffish_read.env]
TAFFISH_MCP_MODE = "readonly"
```

## Claude Code

Register for your account. The `--transport` option separates the environment assignment from the server name.

```sh
claude mcp add --scope user --env TAFFISH_MCP_MODE=readonly --transport stdio taffish_read -- "/absolute/path/taffish-mcp"
claude mcp list
```

## Cursor

Choose one configuration file:

- **This project only:** `.cursor/mcp.json` at the project root.
- **All projects you open in Cursor:** `~/.cursor/mcp.json` in your home directory.

For a new file, use the full [JSON example](#generic-stdio-configuration). For an existing file, merge `taffish_read` into `mcpServers` alongside your other servers.

## Cline

In **MCP Servers**, open the extension's settings JSON, merge the [same example](#generic-stdio-configuration) and save. Configure the CLI separately if you use it.

## Verification

When [upgrading or rolling back](quick-start.en.md#migration), replace all three commands together and restart the server for each connection. Compare `taffish_mcp`, `taf` and `taffish` from `taffish_get_version` with the three terminal results. The server reports its built-in versions.

1. Reconnect and select `taffish_read`. Call `taffish_get_version` with `{"includeIdentity":true}`. For a system installation add `"scope":"system"` to select its receipt. Check `connection.workspace`, `connection.user_home` and `connection.system_home`. Each App lookup defaults to `user`, even on a system service.
2. Check `identity.executable`. Compare `identity.startup_sha256` and `identity.disk_sha256` with `identity.receipt_mcp_sha256` when available. A `null` field means unknown. If `startup_file_unchanged` or `same_bytes` is false, restart the service and [check the installation receipt](troubleshooting.en.md#receipt).
3. Require `mode=readonly`, `management_enabled=false` and `execution_enabled=false`. Check `tools/list` for `taffish_plan_install`. Both `taffish_install_app` and `taffish_start_approved_run` should be absent. Stop if the mode is missing or the tools disagree.
4. Ask the assistant to check the environment and configuration paths on this connection without making changes. Compare `taffish_check_environment` and `taffish_get_config_paths` with your terminal.

<a id="first-query"></a>

### Try an offline lookup

> Use only `taffish_read` to look up the first required positional argument in the built-in help. Cite the section you used. Do not refresh the Index, install Apps or run them.

Ask the assistant to call `taffish_get_help` with `topic=arguments`. With one-based numbering, look for `::$1::`. This verifies access to local help through the client without installing any Apps. If your build lacks a named section, [page through the topic](taffish-mcp.en.md#resources).

For App questions, inspect the tool definitions on this connection first. When `compact` is available, try a [task-based search](taffish-mcp.en.md#find-apps). Omit unsupported fields on older servers.

**Client integration:** The `args` above are server startup arguments only. Read the outer `status` and `executionEligible` by key in the complete [App plan](taffish-mcp.en.md#app-values). For [wrapper compilation](taffish-mcp.en.md#wrapper-preview) results, count the elements of `structuredContent.args` from 0.13.2 onward: `[]` replaces the old `false`, while `[""]` still has one element. If the field is missing, check for a tool error first.

## Troubleshooting

- **Not found:** verify the executable and permissions from the client's host. GUI processes can have a different `PATH`.
- **Wrong mode or tools:** check the server's `env` and selected connection. Restart the process after upgrades or rollbacks. A separately launched Skill process inherits its own environment.
- **Empty inventory** — Check the account and installation roots. To find a shared App, send `"scope":"system"` on that lookup. A read-only connection rejects `userHome` and `systemHome` in tool arguments. For Linux hosts where only the version check works, see [runtime diagnostics](troubleshooting.en.md#linux-runtime).
- **History request rejected** — `taffish_list_history` only reads personal history. Never switch from a failed system request to personal records without permission. See [what queries can disclose](security-model.en.md#where-data-goes).

## Safety Notes

Read-only MCP still returns local data. Review what the client sends to the model. Keep shell access, credentials, client approvals and [TAFFISH permissions](security-model.en.md) separate.
