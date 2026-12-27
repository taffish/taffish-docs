# TAFFISH MCP 指南

[English](../en/taffish-mcp.en.md) | [中文](taffish-mcp.cn.md)

> “请核对我安装的 Scanpy 1.13.1-r1。只想列出可用的数据集，应该用哪个参数？预览一下，别运行。”

`taffish-mcp` 是随 TAFFISH 提供的本机 stdio 服务。上面的问题用一条 `readonly` 连接就够了。以下按 **0.13.2** 说明，使用前请核对客户端实际连接的版本。旧版：[0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/taffish-mcp.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/taffish-mcp.cn.md)。

## 目录

- [什么时候使用](#什么时候使用) · [安装与验证](#安装与验证) · [客户端配置](#mcp-客户端配置)
- [模式与工具](#当前工具接口) · [离线参考](#资源) · [Prompts](#prompts)
- [按用途找 App](#find-apps) · [按类型填值](#app-values) · [包装器参数](#wrapper-preview) · [长预览与脚本纠错](#shell-pages)
- [查用法和预览](#典型工作流) · [执行条件与审批](#安全模型) · [故障排查](#故障排查) · [当前边界](#当前边界)

## 什么时候使用

只查公开资料可从 [Hub](taffish-hub.cn.md) 或[随包 Skill](agent-skill.cn.md) 开始，无需注册 MCP。要让助手核对本机安装、解释某个参数组合或检查工作目录中的脚本，再用本机 MCP。只用终端也可以看 [App 参数指南](app-interfaces.cn.md)。

## 安装与验证

按[快速开始](quick-start.cn.md#install)安装后，在客户端所在机器检查：

```sh
command -v taffish-mcp
taf --version
taffish --version
taffish-mcp --version
```

终端能找到程序不代表客户端已经接入。安装器不会改写客户端的 MCP 设置。

## MCP 客户端配置

以支持 `mcpServers` 的客户端为例。替换为可信程序的绝对路径，无需启动参数。让客户端从目标项目目录启动服务，保存后重连。

```json
{
  "mcpServers": {
    "taffish": {
      "command": "/absolute/path/to/taffish-mcp",
      "args": [],
      "env": {"TAFFISH_MCP_MODE": "readonly"}
    }
  }
}
```

<a id="特定客户端接入"></a>

### 核对实际连接

参见[客户端接入指南](mcp-clients.cn.md)。每次接入、升级或回退后，在**该客户端**调用 `taffish_get_version` 并查看 `tools/list`。有多个服务时，按服务名和工具名一起选。Skill 启动的进程与已注册的服务可能不同。

- 看 `mode`、`management_enabled`、`execution_enabled` 和实际工具列表。要求只读时，须确认 `readonly`、两项均为 `false` 且工具吻合。仅见 `execution_enabled=false` 不能排除 `classic`。旧版若未报告模式，不能认定只读。
- 核对 `connection` 的工作目录、安装范围、个人和系统根目录及覆盖设置。需要排查混用时传 `{"includeIdentity":true}`，比较 `identity` 中的程序路径、启动与磁盘摘要及安装收据。`null` 表示未知；文件一致也不能证明发布者身份。

<a id="当前工具接口"></a>

## 先选模式，再选工具

进程启动时由 `TAFFISH_MCP_MODE` 决定。未设置时为 `classic`，不认识的值回退到 `readonly`。助手不得自行切换模式来获取权限。

| 模式 | 允许的操作 |
| --- | --- |
| `readonly` | 查询、验证、编译和预演，无管理写入或执行。 |
| `classic` | 还可按授权更新索引、管理安装、创建和构建项目。执行关闭。 |
| `execute` | 无管理写入。配好执行器后，可为合格计划申请独立审批、启动已批准的任务、查回执。 |

各模式均可用 `taffish_plan_install` 和 `taffish_plan_uninstall` 预演。传一个 `target` 或非空数组 `targets`，只有单个目标可带 `version`。**不要传 `dryRun`**，即使是 `true` 也会被拒绝。预演安装时逐项查看 `path_effects` 和 `dependency_preview`，核对哪些路径会被替换、哪些直接依赖尚未解析。实际批量操作中途失败时，先前的更改仍会保留。

读取个人历史前请先征得许可，记录可能包含共享 App 的运行信息。`resources/list` 只列出资源，`resources/read` 读取 `taffish://history` 时会返回最近 20 条记录。用 `taffish_list_history` 查询时，省略 `scope` 或传 `"scope":"user"`。`"scope":"system"` 和 `systemHome` 都会被拒绝。用户要查系统历史时，不要改查个人记录。

只有 `classic` 提供以下五项管理操作，更改前请先征得同意。

- `taffish_install_app` 和 `taffish_uninstall_app` 默认 `dryRun: true`，改成布尔值 `false` 才实施。安装可能下载依赖和描述包。逐项核对结果中的 `installed_p` 和 `interface`。
- `taffish_update_index` 默认只刷新索引并记录来源。传 `syncInterfaceCatalog: true` 才会额外尝试核验并缓存 `catalog.json`。请单独看 `interface_catalog.status`：即使索引已保存，清单同步仍可能返回 `failed`。两种方式都不下载资料 ZIP，也不替换已启用的参数资料。
- `taffish_create_project` 创建文件；`taffish_build_project` 可写入启动器和快照。从 0.13.2 起，Flow 依赖一致时保留 `taffish.toml`；不一致时，即使构建命中缓存也可能重写 `[dependencies]`，移除旧条目和段内注释。

### 软件已是最新版，参数资料也最新吗？

在任一模式下向 `taffish_check_outdated` 传 `{"target":"scanpy","scope":"user"}`。它只读本机记录。即使 `items` 中的软件状态是 `current`，某个已安装版本的资料仍可能是 `outdated`。

在 `interfaces` 中按 `name` 和 `version_id` 找到该版。先看 `status` 和 `reason`，再对比已启用的资料（`active`）和索引推荐的资料（`recommended`）。若推荐来自 Catalog，`cached` 表示本机是否已缓存 ZIP，`requires_fetch` 表示更新是否还需下载。缓存不等于启用。

单独更新资料和修复安装都只能用 CLI。请在原安装范围内预演，系统安装加 `--system`。使用包名和包含 `-rN` 的完整版本选择器。若[精简信息](app-interfaces.cn.md#pin-release)中的 `version_id` 与已装版本一致，可直接复制 `selector` 代入下方的 `SELECTOR`。

- **只更新资料**：`taf upgrade --interfaces APP SELECTOR --dry-run`。核对推荐的资料并获准后，把 `--dry-run` 换成 `--yes`。
- **安装本身损坏**：`taf install APP SELECTOR --repair --dry-run`。另行获准后去掉 `--dry-run`。不要用 MCP 强制重装或卸载来代替修复。

<a id="资源"></a>

## 离线查语言和项目规则

用 `resources/list` 查看资源。读取 `taffish://docs/reference`，或向 `taffish_get_help` 传 `{"topic":"reference"}`，即可看到随程序内置的英文目录，无需源码目录。以下 JSON 均为**工具参数**，不是 shell 命令。

从当前服务的目录复制节名。若该构建缺少下例章节，可去掉 `section`，按 `topic` 翻页。

例如，检查 `::$1::` 这样的必填位置参数时，向 `taffish_get_help` 传：

```json
{"topic":"arguments","section":"Required Positional Arguments","limit":256}
```

`taffish_get_help` 的 `offset`、`limit` 和 `nextOffset` 都按字符计算。保持主题和章节不变，把返回的 `nextOffset` 作为下一次的 `offset`，直到 `null`。想看简短的管道示例，可查 `topic=flow` 和 `section=Quick start`。其他主题还有 `language`、`project-spec`、`shell` 和 `containers`。

源码和文件编译工具每次接受的源文本上限为 1 MiB，按 UTF-8 字节计算。App 和项目的检查、用法摘要工具可传 `helpMaxBytes`。只有 `taffish_inspect_project` 还可传 `releaseMaxBytes`。两项上限也按 UTF-8 字节计算，默认各为 262144，须传非负 JSON 整数，传零返回空文本。

用 `taffish://mcp/tools` 查工具定义，用 `taffish://mcp/safety` 查权限。`taffish://installed`、`taffish://index/summary` 和 `taffish://project/current/summary` 分别反映本机安装、索引和当前项目，可能包含私有信息。

## Prompts

用 `prompts/list` 查看可用模板，用 `prompts/get` 取得引导。例如 `inspect-taffish-app` 检查 App，`explain-taf-source` 解释源码，`debug-taffish-project` 帮助排错。`prepare-taffish-publish` 只引导发布前检查。模板不授予写入或执行权限。

<a id="find-apps"></a>

## 按用途找 App

只知道要做质量控制时，可先查本地索引。已知 App 和版本时，直接查该版。先看 `tools/list` 中各工具的输入声明，旧服务可能忽略未声明的字段。若不支持 `compact`，省略该字段，缩小查询范围。把下面这组工具参数传给 `taffish_search_apps`。

```json
{"query":"quality control","scope":"user","compact":true,"limit":3}
```

- 在 `matches` 中比较用途与版本。`matched_fields` 列出命中的元数据字段。要确认某个词是否完整列在关键词中，用 `taffish_get_app_info` 查 `meta.keywords`，缺失时省略 `compact` 查 `record.meta.keywords`。
- 精简搜索默认每页 5 条，上例取 3 条。保持查询、范围和页大小不变，把 `nextOffset` 作为下一次的 `offset`，找到目标或收到 `null` 即可停止。索引刷新后从头查。`taffish_list_apps` 的精简清单也按记录翻页，结果在 `items`。`mode=online` 查本地索引，`mode=local` 查本地安装。
- 已知具体发行版时，向 `taffish_get_app_info` 传 `{"target":"gget","version":"0.30.8-r2","compact":true}`。比较选中的 `version_id` 与推荐的 `latest`。只有上游版本时，先用 [CLI 选版](app-interfaces.cn.md#pin-release)，再把 `selector` 传给 MCP 的 `version`。另用 `taffish_locate_app` 核对同一范围的安装。

搜索命中无法证明某个参数可用。遇到空结果，先确认索引确实可读，再试更具体的词或同义词。

<a id="典型工作流"></a>

## 从本机用法到调用预览

### 1. 找到实际安装的版本

分别向 `taffish_locate_app` 和 `taffish_get_app_interface` 传入：

```json
{"target":"scanpy","version":"1.13.1-r1","scope":"user"}
```

前者查安装，后者离线读取该安装已启用的 `help-v1` 描述，无需可写的临时目录。核对 `version_id` 和 `app.version`。共享安装须另查 `scope: "system"`，即使服务本身来自共享目录。`taffish_get_app_info` 完整结果中的 `record.interface` 是本地索引的推荐，不能证明已经安装或启用。把某次源码提交归到本机 App 前，先在 `taffish_inspect_app` 中核对 `trust.origin_kind` 和 `trust.source_commit_verified`。

版本要带 `-rN`。也可直接把定位结果中的 `artifact_name` 作为 `target` 并省略 `version`。`version` 会去掉一个小写 `v` 标签前缀，保留大写 `V`。若版本 ID 为 `v1.2.3-r1`，请传 `vv1.2.3-r1`；只传 `v1.2.3-r1` 会选中 `1.2.3-r1`。

### 2. 从入口查到参数

继续调用 `taffish_get_app_interface`。保留原来的 `target`、范围和版本，带回 `interfaceSha256` 和 `provenanceSha256`，分别固定描述内容和来源证据。查询工具不接受名为 `appRef` 的参数。

1. 可加 `"compact":true` 查入口、参数 ID 和用法键。先核对 `profile` 为 `help-v1`，`app.version` 是完整包装版本，`revision` 是描述修订号。若 `explicitEntryRequired=true`，必须选定入口。只有已声明的 `#main` 可作默认入口。从 `entries[].id` 选 `entry`。若返回 `#datasets`，选它查用法与参数。即使键名超过 512 个字符，也要完整传回。
2. 从 `scenarios[].key` 和 `parameters[].id` 取值。单个参数的精简页保留定义和 `defaultLexemes`，可能省略完整规则和风险。规划前去掉 `compact`，用 `"entry":"#datasets"`、`"scenario":"list"` 和 `"parameter":"listDatasets"` 核对完整用法。单查参数没有场景。`common` 列常用项，必填条件要查类型、默认值和规则。
3. 客户端截断结果时，若工具支持 `pageBytes`，可减至 2048 后重新查询。该值限制编码后的单页或单片，外层协议还占空间。翻页时在同一连接上原样保留选择条件、`compact`、`pageBytes` 和摘要。原先省略的选项继续省略。将 `nextOffset`、`nextCursor` 作为 `offset`、`cursor` 传回，直到 `nextCursor=null`。
4. 出现 `fragment` 时，游标可能前进而偏移量不变。按顺序拼齐当前页，核对合并后 UTF-8 字节的 `frameSha256` 再解析。切换选择、修改页大小或游标过期时，去掉 `queryId`、`cursor` 和 `offset` 重新查。若摘要变化，重新核对来源并规划。

<a id="app-values"></a>

### 3. 预览参数组合

若本机确实返回上述入口和用法，把下面两个占位符换成**同次本机查询**的摘要，并核对 `appRef` 和 `scope` 后再传给 `taffish_plan_invocation`。

```json
{
  "kind": "app",
  "appRef": "taf-scanpy-v1.13.1-r1",
  "scope": "user",
  "interfaceSha256": "<interfaceSha256>",
  "provenanceSha256": "<provenanceSha256>",
  "entry": "#datasets",
  "scenario": "list",
  "values": {"listDatasets": true}
}
```

`values` 用参数 ID（`listDatasets`），不用命令行选项（`--list-datasets`）。按声明传原值，不加 Shell 引号，也不传 `args`。保留 `0`、`false`、`""` 的类型，未指定的参数省略。有 CWL 默认值时，缺键和显式 `null` 都会回填默认值，但只有后者算 `supplied`。示例值不是默认值。

其他用法若需要路径，看对应参数的**声明类型**。下表每项都是 `values` 中一个键的值，请换成实际路径。

| 声明类型 | JSON 值 |
| --- | --- |
| `File` | `{"class":"File","path":"example.nwk"}` |
| `Directory` | `{"class":"Directory","path":"example-dir"}` |
| `string` | `"example.nwk"` |

`File` 和 `Directory` 不接受裸字符串（诊断码 `invalid`）。只传 `class` 仍缺路径映射（`needs_resource`）。请补上 `path`，不要照抄帮助中的 `resourceHint`。

先看 `structuredContent` 外层的 `status` 和 `executionEligible`。从 0.13.2 起，App 计划的文本预览优先显示这两项。客户端仍应按键读取完整对象。正常预览可能没有 `ok`，`isError=false` 也可能伴随无效输入。

- 若绑定受阻，先查外层 `diagnostics` 中具体的 `field`、`message` 和适用的 `rule`，再看通用的 `not_ready`。数组下标从 0 起。遇到 `needs_input` 时检查缺项，按提示更正类型或补齐资源后重新规划。
- 有 `binding` 时查看 `binding.diagnostics` 和 `binding.assessment.effects`，否则在外层查 `assessment.effects`。缺少信息时仍不能排除覆盖文件等风险。
- 本例外层 `argv` 应为 `["taf-scanpy-v1.13.1-r1","scanpy-prepare-datasets","--list-datasets"]`，`executed=false`。`binding.argv` 首词为描述中的 `taf-scanpy`。请勿把 `argv` 用空格拼成 shell 命令。
- `binding.status=ready` 只说明参数已绑定。只读连接上外层仍为 `status=preview_only`、`executionEligible=false`，原因见 `restriction`。传入 `context` 时，即使值为 `{}`，也只可预览。只有 `executionEligible=true` 才能[申请独立审批](#安全模型)。

<a id="wrapper-preview"></a>

### 4. 另查包装命令、脚本或 Flow

预览包装器需要匹配的本地索引记录和已安装源码。向 `taffish_compile_app_invocation` 传入：

```json
{"target":"scanpy","version":"1.13.1-r1","scope":"user","args":["scanpy-prepare-datasets","--list-datasets"]}
```

`args` 是调用端 Shell 解析、启动器处理后剩下的字符串数组。去掉启动器名和它消耗的 `--` 或 `--compile`，保留程序、子命令、上游自己的 `--` 和下一层 Shell 仍需要的字面字符。例如[拼接 Shell 文本的示例包装器](taf-script-tutorial.cn.md#wrapper-calls)中，标题在 `values` 里是 `"A (B)"`，在 `args` 中则是 `"'A (B)'"`。普通逐项转发不加这层单引号。

- 编译结果中，`compiled=true` 看 `shell`，`compiled=false` 看 `error`。两者都返回 `executed=false`、`app_option_validity=unknown`。编译不能验证上游选项，也不能绕过失败的规划。
- 从 0.13.2 起，编译成功或失败时 `structuredContent.args` 都是数组。省略 `args` 或传 `[]` 均回显 `[]`（此前为 `false`），`[""]` 是一个空字符串参数。按数组长度判断。若安装查询等前置步骤失败，可能没有该字段。

**脚本和 Flow**

- 用 `taffish_validate_source` 检查草稿，或用 `taffish_compile_source` 预览。见[纠错示例](agent-skill.cn.md#check-draft)和 [TAF 教程](taf-script-tutorial.cn.md)。
- 查询 `taffish_inspect_project` 时，先确认 `project.ok`，再根据 `paths.main_file` 判断声明的入口。项目检查失败时，请直接核对 `taffish.toml` 的 `[package].main`。资源 `taffish://project/current/src/main.taf` 始终指向这个固定路径。
- 已保存脚本或项目可用 `taffish_plan_invocation`，分别传 `kind: "file"` 和 `path`，或 `kind: "project"` 和 `startDir`。`args` 为字符串数组；用 `inputs`、`outputs` 列出文件。`stdin` 只能指定输入文件，省略表示 EOF，不读取协议流。

<a id="shell-pages"></a>

#### 逐页核对生成的 Shell

先确认 `taffish_compile_source` 的输入声明支持分页，再传入以下参数。本例刻意把一页限制在 8 个字符，便于观察翻页。普通短预览省略 `limit` 和 `offset` 就能直接查看 `shell`。

```json
{"source":"<shell>\ncat \"::$1::\"\n","args":["demo reads.txt"],"limit":8}
```

1. 检查 `isError` 和 `structuredContent.ok`。若把 `args` 改成 `[]`，应提示缺少 `$1`。补回参数再试。遇到语法错误，先看 `error.line`、`error.column`、`error.message` 和可用的 `error.hint`。
2. 每次都会重新编译，保留源码、参数和页大小，带回 `shellSha256`，把 `nextOffset` 作为下一次的 `offset`。它按字符计数，直到 `null`。`taffish_compile_file` 用 `path` 指定文件，续读方法相同。
3. 顺序拼接 `shellPart`，核对全文的 UTF-8 字节数 `bytes` 和 SHA-256 摘要 `shellSha256`。预览变化时丢弃片段，重新读取。完整预览中应看到 `cat "demo reads.txt"`。去掉源码中的双引号仍可能编译成功，但 Shell 会拆开文件名。只查看预览，不执行片段或拼接结果。

**查看 Flow 各步，不运行流程。**

1. 向 `taffish_summarize_file` 传 `path`，或向 `taffish_summarize_source` 传 `source`。先看 `flow.issues`，再看各步的 `streams` 和按顺序列出的 `redirects`。在 `a | b < file` 中，`b` 从文件读取。遇到 `shell=partial` 或 `streams=null` 时，先查看编译生成的 shell 再判断数据去向。
2. 加上 `step: 1` 重查源码中的第一处内联调用。核对 `flow.child.status` 和选中的版本，再把 `flow.child.help_query` 传给 `taffish_get_app_interface`。在 `classic` 下传入的 `userHome` 或 `systemHome` 只对本次摘要有效。后续要连接配置了同一安装根目录的服务。
3. 若已声明槽位，用父级入口、场景、摘要和 `slot` 查询。当 `slotResolution.helpResolved` 为真时，直接用 `slotResolution.helpQuery` 的原始内容查询子级帮助。继续查下一层槽位时，才加上返回的 `trail`、子级场景和槽名。父级预览和子级帮助都不能证明实际参数转交或数据流。

<a id="安全模型"></a>

## 何时可以申请执行

只查用法到此即可。确需运行时，先读[安全模型](security-model.cn.md)和[客户端配置](mcp-clients.cn.md)。若助手或其他连接能改动审批记录、可信程序或策略，或能在同一账号任意运行命令，不能保证独立审批，请保持只读。

由可信启动方在单独的 `execute` 连接上指定：

- `TAFFISH_MCP_RUNNER` 使用启动服务的同一个可信程序的绝对路径。路径末尾须为 `taffish-mcp` 或以 `taffish-mcp-` 开头，使用符号链接时也检查链接名。另一份副本即使内容相同也会被拒绝。
- `TAFFISH_MCP_ENGINE` 须指向本机引擎的绝对路径。文件名必须是 `docker` 或 `podman`，后者仅限 Linux。即使 `execution_enabled=true`，也须用 `taffish_check_execution` 检查引擎。
- `TAFFISH_MCP_STATE` 须填写已有目录的真实绝对路径。目录须归运行服务的账户所有，权限恰为 `0700`。状态目录与工作区须为不同目录，且互不包含。
- Docker 通过本机 Unix 套接字连接。服务启动环境中的 `DOCKER_HOST`、`DOCKER_CONTEXT`、`CONTAINER_HOST` 和 `CONTAINER_CONNECTION` 应未设置或为空。
- 用 `TAFFISH_MCP_IMAGE` 固定一个已核准的完整本地镜像 ID，或用 `TAFFISH_MCP_IMAGES` 指定 1 至 64 个互不重复的 ID，逗号分隔。二者只选其一。未声明镜像时必须用前者。镜像须提供 `/bin/sh`、`ln`、`wc` 和 `cat`，不可带隐式卷。声明的镜像还须满足 `Config.Entrypoint` 未设置或为空。

一次仅用一个镜像，不联网、不拉取镜像、不挂载宿主项目或家目录。输入按只读方式复制，须为无其他硬链接的普通文件。不支持目录树、嵌套容器或 Apptainer 执行。

输入和输出只能用文件名，例如 `reads.fastq`，不能带 `data/` 等目录。每个名称限 1 至 128 个字符，首字符须为 ASCII 字母、数字或下划线，后续还可用空格、点、加号和连字符。输入和输出合计不得超过 `maxFiles`，且忽略大小写后不能重名。指定 `stdin` 时，大小写须与已声明的输入名完全一致。

App 仅 `help-v1` 的 `dispatch=program` 入口能进入执行审核。`host` 和 `flow` 只能预览。默认还要求已安装的工具有来源提交和匹配的单一声明镜像。文件、本地项目、已安装 Flow 中的程序入口，以及缺少来源提交或声明镜像的 App，还需受信启动方明确设置 `TAFFISH_MCP_ALLOW_CODE=1`。这不能绕过入口限制、其他检查或审批。

### 从送审到查回执

1. 在 `execute` 连接调用 `taffish_check_execution`，参数为 `{}`。`disabled` 表示无执行接口；`blocked` 时查 `issues[].next`；`checked` 只是初检通过；`needs_plan` 要用具体计划检查镜像。重新核对安装和描述，**在这条连接上**重新规划。`resources` 只能收紧启动时 `TAFFISH_MCP_LIMITS` 设定的上限或默认上限。
2. 只有 `executionEligible=true` 才可继续。用 `planId` 调 `taffish_get_plan_summary` 核对冻结版本、参数、输入摘要、镜像、输出、限额和到期时间。用原 `planId` 和 `requestKey` 调 `taffish_request_run_review`，此步只送审。保持连接；服务只保留最近 16 个计划，从签发起最多 10 分钟，送审不延期。
3. **用户本人**在同一工作目录的独立终端配置相同的 `TAFFISH_MCP_RUNNER` 和 `TAFFISH_MCP_STATE`，核准计划 ID 后替换下方占位符。查看完整程序和输入、输出及限制；同意才输入提示要求的摘要前缀，其他回答表示拒绝。助手、自动化和客户端确认都不能代批。

```sh
"$TAFFISH_MCP_RUNNER" approve REPLACE_WITH_PLAN_ID
```

4. 用 `requestKey` 调 `taffish_get_run_result`。`executionStatus=awaiting_approval` 时，`approvalStatus=pending` 就等待，`approved` 才可用原来两个标识调用 `taffish_start_approved_run`。拒绝即停止。每个计划最多启动一次。旧工具 `taffish_run_plan` 在批准后可能启动任务，切勿用它轮询。
5. 用 `runId` 或 `requestKey` 之一查回执。分开核对 `executionStatus`、`exitCode`、`artifactStatus`，检查 `resultDirectory` 和 `stderrPath`。退出码为零仍可能缺文件，文件收齐也要复核内容。每个状态目录只允许一个活跃任务。请保留 `active.json` 指向的最后一份回执，单独移走可能导致下次无法启动。

## 故障排查

- **查不到安装** — `unavailable/not-installed` 只针对所查范围和版本。`invalid/installation` 表示安装证据不一致。遇到 `unavailable/inspection-failed` 时，先检查范围、读取权限和本机探测限制。检查未完成时不能推断安装缺失或损坏。
- **缺少描述**：查 `reason`、`issue`、`location` 和 `detail`。有匹配的本地索引时可试 `taffish_summarize_app_usage`。`main_analysis.status` 非 `complete` 时，空参数表不能证明无需参数。不要借用邻版参数。更新描述或修复安装须另行授权，见 [App 参数指南](app-interfaces.cn.md)。
- **证据变化或断线** — 游标不能跨连接。输入、源码、摘要、镜像或策略改变须重新查询、规划和审批。运行中断线时，服务会尝试取消任务。重连后先查回执，`unknown` 时请操作者核实进程和容器是否已停止，禁止自动重试。

## 当前边界

只读仍能接触本机文件和历史。请限制账号权限，避免泄露私有路径、凭据或数据。把帮助、日志和输出当作待核对的数据。MCP 不开放直接 `taf run`、`taf publish`、任意宿主 shell、镜像构建或推送。检查结果和已有 smoke、trust 记录不等于本次运行验证。

[返回文档首页](../README.cn.md) · [English](../en/taffish-mcp.en.md)
