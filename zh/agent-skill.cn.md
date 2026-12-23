# 用 TAFFISH 辅助复现分析

[English](../en/agent-skill.en.md) | [中文](agent-skill.cn.md)

**适用于 TAFFISH 0.13.0。** 安装后请在客户端核对实际加载的 Skill 路径。多个副本可以同时存在，各客户端的发现顺序可能不同。

## 选哪个入口？

| 问题 | 从哪里开始 | 可以核实什么 |
| --- | --- | --- |
| 这个版本提供了什么？ | [Hub](taffish-hub.cn.md) | 发行记录、示例和已提供的说明，无需本机安装。 |
| 这次分析能否复现？ | Skill | 引导助手核对输入、版本、命令及缺失的证据。 |
| 本机到底装了什么？ | [本机 MCP](taffish-mcp.cn.md) 或 `taf which` | 某个安装层级的本机记录。命令预览并不是运行结果。 |

Skill 为兼容的助手提供指引，帮助读写 TAF 脚本、核对参数、比较结果。只凭你提供的记录或公开资料也能开展核对。加载说明本身不会安装 App 或改动客户端配置。

## 试一次小范围核对

> 我有一份记录，只写了“FastQC 0.12.1”。要复现它还缺什么？请查公开发行资料，有本机记录时再做对照。分开列出证据，只做查询，不安装或运行。

上游版本号没有指定包装修订。先[查公开版本](https://taffish.github.io/ai/fastqc/index.json)。如需核对 `0.12.1-r1`，可对照 `taf which fastqc 0.12.1-r1 --json`。缺少本机证据时保留未知。

准备重跑时，可用 Skill 随附的 `assets/handoff.md` 记录完整命令、输入校验值、镜像、容器后端、输出和比较标准。版本一致不等于结果一致。

## 找到 Skill

0.13.0 [平台包](quick-start.cn.md#install)包含 `reproducible-bioinformatics`。安装器在 `<TAFFISH_HOME>/share/skills/` 管理一份副本。标准个人安装会在下面两个目录建立链接。[共享安装](system-administration.cn.md)保留个人目录原状。可用安装器的 `--dry-run` 预览路径。

```sh
readlink ~/.agents/skills/reproducible-bioinformatics
readlink ~/.claude/skills/reproducible-bioinformatics
```

如果单独导入 Skill，请保留整个 `reproducible-bioinformatics` 目录，包括 `SKILL.md`、脚本和参考文件。TAFFISH 安装器不会更新这类独立副本。

刷新客户端的 Skill 列表或重启客户端，再查**实际加载路径**。名为 `taffish` 的旧条目和其他副本可能同时存在。文件链接本身不能证明客户端已发现或使用它。

**安装成功却看不到链接？** 显式指定非空路径时，即使填的是默认值，安装器也按自定义安装处理，默认不新建链接。请同时检查命令行和环境变量：

- `--prefix`、`--bin-dir`、`--taffish-home` 分别对应仅供安装器使用的 `TAFFISH_INSTALL_PREFIX`、`TAFFISH_INSTALL_BIN_DIR`、`TAFFISH_INSTALL_HOME`。同一项以命令行选项为准。
- 单独指定的命令目录和数据目录优先。前缀只补齐未指定的目录，分别为 `<prefix>/bin` 和 `<prefix>/share/taffish`。
- 仍未指定的目录按安装范围取默认值。个人安装设置了 `TAFFISH_USER_HOME`，或系统安装设置了 `TAFFISH_SYSTEM_HOME`、`TAFFISH_SYSTEM_BIN_DIR` 中任一项，也算自定义安装。

需要全部链接时加 `--skill-links all`，不能与 `--no-skill` 同用。

| 安装器选项 | 效果 |
| --- | --- |
| `--skill-links all` / `detected` | 未自定义路径时默认用 `all`。`detected` 会建通用链接，只有在 `~/.claude` 等上级目录已存在时才建对应客户端链接。 |
| `--skill-links none` | 更新受管副本，不新建链接。已有链接仍会指向更新后的内容。每次升级按需重新指定。 |
| `--no-skill` | 跳过部署，同一安装目录记住此选择。已有副本和链接仍可使用。 |
| `--with-skill` | 重新启用并恢复缺失的链接，默认使用 `all`。显式指定任一 `--skill-links` 模式（含 `none`）也会重新启用部署。 |

更新 Skill 请用安装器。`taf update` 和 `taf upgrade` 都不会更新它。旧版包、非标准包、单独下载程序、`--verify none` 或以 root 身份做个人安装时，会跳过部署。此时明确要求部署会失败。即使命令能用，也请查看[安装摘要与收据](troubleshooting.cn.md#receipt)。

## 核实连接

有终端权限时，助手可通过 `scripts/mcp.sh` 单独启动 `taffish-mcp`，无需[注册服务](mcp-clients.cn.md)。脚本不接收参数。设置了 `TAFFISH_MCP_BIN` 时，优先使用它指定的可信绝对路径。未设置时，安装版读取 `<TAFFISH_HOME>/share/skills/.taffish-local` 中的绑定，独立副本在 `PATH` 的绝对路径中查找。指定路径或绑定无效时，脚本会报错退出。

服务以调用者身份运行，继承启动环境的 `TAFFISH_MCP_MODE`。默认模式 `classic` 允许管理写入，执行关闭。只读使用时，请在启动脚本的环境中设置 `TAFFISH_MCP_MODE=readonly`。单独注册的服务另有配置。

使用前以及升级或回退后，请重连并用 `taffish_get_version` 和 `tools/list` 逐条核实。只读使用须确认 `mode=readonly`、`management_enabled=false`、`execution_enabled=false`，且工具列表吻合。服务未报告模式时，先停用这条连接。[MCP 权限](security-model.cn.md)不会限制独立的终端权限。提示词中避免携带凭据与敏感记录。
