# 用 TAFFISH 辅助复现分析

[English](../en/agent-skill.en.md) | [中文](agent-skill.cn.md)

**适用于 TAFFISH 0.13.2。** 安装后请在客户端核对实际加载的 Skill 路径。多个副本可以同时存在，各客户端的发现顺序可能不同。旧版：[0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/agent-skill.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/agent-skill.cn.md)。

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

<a id="check-draft"></a>

## 让助手检查一份草稿

先[核实实际连接](#核实连接)处于 `readonly` 模式。Skill 单独启动的服务继承自己的环境，在提示词中写“只读”不会更改服务权限。

> 用 Reproducible Bioinformatics 检查下面的 TAF。输入文件名是 `demo reads.txt`。先指出问题，给出最小修改，再用只读 MCP 预览。返回修正后的 TAF，不写文件，不运行脚本。

这份草稿的占位符少了结尾的 `::`。

```text
<shell>
cat "::$1"
```

1. 让助手用 `taffish_validate_source` 检查草稿。查看 `error.message` 和 `error.hint`。本例应定位到第 2 行第 6 列，将该行修正为 `cat "::$1::"`。
2. 用 `taffish_compile_source` 预览修订稿。若提示缺少 `$1`，保留必填占位符，传入 `"args":["demo reads.txt"]`。一个路径占一个数组元素。
3. 在生成的 Shell 中确认 `cat "demo reads.txt"` 保留了一个文件名。换一条带空格的示例路径再查一次。若仍失败，说明卡在哪一步，保留原报错。

这个例子只检查普通空格。处理其他 Shell 特殊字符时另查引用方式。没有 MCP 时，获准使用本机终端后可按 [TAF 教程](taf-script-tutorial.cn.md)编译预览。只能阅读文本时，标明尚未编译。

检查 Flow 时也可以问“这条管道的第二步实际从哪里读取输入？父流程有没有原样转交带空格的参数？”请助手对照[生成的 Shell 和各步参数](taffish-mcp.cn.md#shell-pages)。用 MCP 运行计划仍需[独立审批](taffish-mcp.cn.md#安全模型)。

## 把终端命令改成预览

> 请核对这个版本的入口，把我的命令改成只读预览。保留程序、子命令和上游的 `--`。标题 `A (B)` 应是一个参数。指出哪里还会经过 Shell 解析，不运行命令。

随包的 `references/apps.md` 和 `references/workflows.md` 说明了如何[迁移包装器调用](taf-script-tutorial.cn.md#wrapper-calls)。标准启动器预览把 `--compile` 放在首位，**`-- --compile` 会进入运行分支**。用 MCP 时，[按类型规划](taffish-mcp.cn.md#app-values)给 `values` 原值；[编译包装器](taffish-mcp.cn.md#wrapper-preview)给 `args` 启动器处理后剩下的字符串。请助手说明核对到哪一层，编译成功不能证明上游收到了完整标题。

## 找到 Skill

从 0.13.0 起，[平台包](quick-start.cn.md#install)包含 `reproducible-bioinformatics`。安装器在 `<TAFFISH_HOME>/share/skills/` 管理一份副本。标准个人安装会在下面两个目录建立链接。[共享安装](system-administration.cn.md)保留个人目录原状。可用安装器的 `--dry-run` 预览路径。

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

升级时，请用 [0.13.2 安装器](quick-start.cn.md#migration)一并更新三个命令和受管 Skill。原版 0.13.0 脚本只识别同版包内的 Skill。`taf update` 和 `taf upgrade` 都不会更新它。0.13 之前的包、非标准包、单独下载程序、`--verify none` 或以 root 身份做个人安装时，会跳过部署。此时明确要求部署会失败。即使命令能用，也请查看[安装摘要与收据](troubleshooting.cn.md#receipt)。

## 核实连接

有终端权限时，助手可通过 `scripts/mcp.sh` 单独启动 `taffish-mcp`，无需[注册服务](mcp-clients.cn.md)。脚本不接收参数。设置了 `TAFFISH_MCP_BIN` 时，优先使用它指定的可信绝对路径。未设置时，安装版读取 `<TAFFISH_HOME>/share/skills/.taffish-local` 中的绑定，独立副本在 `PATH` 的绝对路径中查找。指定路径或绑定无效时，脚本会报错退出。

服务以调用者身份运行，继承启动环境的 `TAFFISH_MCP_MODE`。默认模式 `classic` 允许管理写入，执行关闭。只读使用时，请在启动脚本的环境中设置 `TAFFISH_MCP_MODE=readonly`。单独注册的服务另有配置。

使用前以及升级或回退后，请重连并用 `taffish_get_version` 和 `tools/list` 逐条核实。只读使用须确认 `mode=readonly`、`management_enabled=false`、`execution_enabled=false`，且工具列表吻合。服务未报告模式时，先停用这条连接。[MCP 权限](security-model.cn.md)不会限制独立的终端权限。提示词中避免携带凭据与敏感记录。
