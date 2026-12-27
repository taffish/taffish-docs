# TAFFISH 安全模型

[English](../en/security-model.en.md) | [中文](security-model.cn.md)

核对 TAFFISH 时，先区分三个问题：下载的文件是否匹配发布清单，安装的 App 是否对应所选版本，谁有权读取数据或启动任务。任何一项通过都不能替代另外两项。

本文说明 TAFFISH 0.13.2 的安全边界。旧版请看 [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/security-model.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/security-model.cn.md)。平台要求和固定安装本版的命令见[快速开始](quick-start.cn.md#install)。只想让助手查看项目时，先看[只读连接](#mcp-与-ai-安全边界)。

## 目录

- [范围](#范围)
- [源码与漏洞报告](#源码与漏洞报告)
- [Release 载荷完整性](#release-载荷完整性)
- [安装器与镜像行为](#安装器与镜像行为)
- [Hub Index 可信 Gate](#hub-index-可信-gate)
- [本地安装校验](#本地安装校验)
- [容器运行边界](#容器运行边界)
- [MCP 与 AI 安全边界](#mcp-与-ai-安全边界)
- [用户建议](#用户建议)
- [当前限制](#当前限制)
- [继续阅读](#继续阅读)

## 范围

分别核对本机命令（`taffish`、`taf` 和 `taffish-mcp`）、安装器和发布文件、Hub 索引、App 源码及镜像。使用助手时，还要核对它加载的 Skill、使用的 MCP 连接，以及客户端和主机授予的权限。

下文说明哪些文件经过校验，哪些信息来自元数据。能否访问源码仓库、镜像仓库和容器引擎取决于主机环境及配置。

## 源码与漏洞报告

本地 TAFFISH CLI/编译器实现已经在
[taffish/taffish](https://github.com/taffish/taffish) 中开源，使用 Apache
License 2.0 授权。

发现疑似漏洞，请根据[安全策略](https://github.com/taffish/taffish/blob/main/SECURITY.md)先私下联系 [security@taffish.com](mailto:security@taffish.com)。说明版本、系统与架构、受影响的命令或组件、最小复现步骤和影响。先移除凭据、私有路径和敏感数据。

## Release 载荷完整性

### 0.11.0 的程序文件校验

0.11.0 release 载荷包含：

```text
target/SHA256SUMS
target/SHA256SUMS.asc
target/TAFFISH-RELEASE-KEY.asc
```

使用 **0.11.0 安装器**从官方 GitHub/Gitee raw 来源安装时，默认 `auto` 模式会在
替换命令前，要求每个选中的二进制与 `SHA256SUMS` 匹配。签名、公钥、`gpg` 和
`gpgv` 均可用时，还会验证清单签名。旧安装器以其自身版本的行为为准。

<a id="0120-候选版的平台归档校验"></a>

### 0.12.0 的平台归档校验

从 [0.12.0](https://github.com/taffish/taffish/releases/tag/v0.12.0) 开始，
官方平台归档采用两层校验：

1. 解包前，按归档旁的 `ARCHIVE-SHA256SUMS` 校验完整归档；根据所选校验模式，
   使用 `ARCHIVE-SHA256SUMS.asc` 和 `TAFFISH-RELEASE-KEY.asc` 验证签名。
2. 解包后、安装前，按包内的 `target/SHA256SUMS` 校验三个程序；该清单有自己的
   签名和发布公钥。

通过 `--local` 选中的平台包，或按标准平台文件名识别出的包，都适用这两层校验，
包括来自镜像、`--url` 或 `--archive` 的包；`auto` 模式也要求两份摘要清单。
其他自定义 bundle 和显式二进制 URL 不会自动获得归档层校验。

从 0.13.0 平台包开始，外层归档校验覆盖随包 Skill、脚本和运行时条款。内层校验只检查对应平台的三个程序文件。服务绑定和发现链接由安装器在本机创建。请[核对客户端实际加载的 Skill](agent-skill.cn.md)。`--skill-links none` 和 `--no-skill` 都不会禁用已有链接。

### 校验模式

| 模式 | 必须通过的检查 |
| --- | --- |
| `auto`（默认） | 官方 raw 安装必须通过程序摘要校验；识别为平台包时必须通过两层摘要校验。签名、公钥、`gpg` 和 `gpgv` 均可用时，还会按固定的发布公钥验签。其他自定义来源缺少程序清单时，可能告警后以未校验状态安装。 |
| `sha256` | 所有适用层的摘要校验均为必需，不要求验签。 |
| `gpg` | 所有适用层均须通过摘要校验，并由固定的 TAFFISH 发布公钥验证签名；缺少校验材料或工具会失败。 |
| `none` | 显式关闭校验，不是等价的回退方案。 |

`auto` 不保证已经验签。离线安装需要验签时，应从可信渠道取得安装器，把平台包、两份归档校验文件和发布公钥放在保存的安装器旁。

**Linux 安装前请先读[运行时条款](system-administration.cn.md#本地安装与运行时条款)。** 即使重装同一版本，安装器也会检查所选包中的 `licenses/LISPWORKS-RUNTIME.txt`。按 `TAFFISH-LW-RUNTIME-2`，安装或使用 TAFFISH 即表示接受条款。安装器告知后直接继续，不再单独询问。第 1 版或无法识别的条款仍需明确接受。用下面的命令可在安装前查看全文，不会运行包内程序。

```sh
sh install-taffish.sh --local --verify gpg --show-runtime-license
```

确认同意适用条款且有权接受后，再执行个人安装。

```sh
sh install-taffish.sh --local --verify gpg --user
```

[安装收据](troubleshooting.cn.md#receipt) `install-receipt.toml` 中，`archive_verification` 记录归档层等级，`verification` 记录两层中较低的等级。Linux 平台包的 `runtime_license_acceptance` 记录接受方式。第 2 版默认记为 `installation`，传入 `--accept-runtime-license` 记为 `flag`，在终端明确接受则记为 `terminal`。安装器拒绝用符号链接（含悬空链接）作收据。

macOS 上，即使 GPG 验签成功，仍须满足 Apple 的代码签名或公证要求。通过浏览器下载的程序可能在安装器检查命令时被系统阻止。

需要明确的边界：

- 载荷摘要或签名不能认证用 `curl | sh` 获取的安装脚本本身；
- 摘要可以发现文件不匹配，但不能认证与载荷一同来自不可信来源的清单；
- 当前 release 流程还不是可复现构建声明；
- 当前 release 流程还不是 GitHub Actions provenance 或 artifact attestation 声明。

高安全环境应从独立可信渠道取得固定 tag 的安装器和发布公钥指纹，先审查脚本，并在
信任公钥前比对指纹、安装前验证载荷。

## 安装器与镜像行为

`--version` 固定载荷版本。要同时固定安装器，请独立核实并审查同一标签的脚本。0.13.2 的 GitHub 安装器优先获取 Release 附件，所需文件不可用时才回到同一标签的 raw 地址。校验时摘要、签名或公钥指纹不符会停止安装。

标准个人安装在交互式 Bash 或 Zsh 环境按需追加 `PATH` 设置，系统安装和自定义路径使用手动设置。先用 `--dry-run` 核对范围、路径、Skill 和配置计划。自行维护启动文件时加 `--no-modify-path`。它保留已有设置并记住选择。需要撤销时，请核对启动文件，只移除 `# >>> TAFFISH PATH >>>` 和 `# <<< TAFFISH PATH <<<` 之间的完整安装段落（含标记），保留自己的改动。[核对命令路径](troubleshooting.cn.md#path)

升级和切换下载入口时默认保留已有配置。安装器的 `--config-profile china --force-config` 会用中国镜像方案替换整个配置文件，包括自定义项。仅在明确需要重置且已备份后使用。`--force` 用于替换身份不明的同名命令，不能重置配置。

替换已有命令前，安装器会核对它是否与新程序相同，或摘要是否匹配该安装范围的收据。旧安装没有收据时，可能运行已有命令的 `--version`，核对命令全名和版本格式。遇到冲突先查明原因，再决定是否用 `--force`。待安装程序的版本检查失败时，会清理本次暂存文件，保留旧命令和收据。若在之后的替换阶段失败，安装器会尝试恢复旧文件。请保留警告中指出的恢复目录。

Gitee 安装器和中国镜像 profile 用于改善 GitHub raw URL 较慢或被阻断时的访问体验。
镜像配置可以重写：

- `taf update` 使用的 index URL；
- `taf install` 使用的 app 仓库 clone URL。

镜像配置不会自动镜像容器 registry。容器镜像通常位于 GHCR，运行 app 的机器仍然
需要能访问对应镜像来源。

Gitee 默认下载 macOS 包时先合并分片，再校验完整归档。`.parts` 清单只检查传输完整性，不能替代带签名的归档清单。`--local` 跳过在线索引更新，仍执行所选的载荷校验策略。

## Hub Index 可信 Gate

TAFFISH Hub 使用 `taffish-index` 生成的静态索引。以 FastQC 为例，第一条命令联网刷新个人索引缓存，接下来两条查询缓存。最后一条只预览安装，已在个人范围安装该版时请跳过。

```sh
taf update --user
taf search --user fastqc
taf info --user fastqc 0.12.1-r1
taf install --user --dry-run fastqc 0.12.1-r1
```

对于每个 app version，index 可以记录：

- app 仓库和 release tag；
- `source.commit`；
- dependency 元数据；
- platform 约束；
- container image 引用；
- container digest 和 platform 元数据；
- `[smoke]` 元数据和 smoke 结果；
- `trust.status`。

对于新的容器化版本，预期 index pipeline 是：

1. 扫描 app 仓库和 release tag。
2. 读取 `taffish.toml`。
3. 校验必要 app 元数据。
4. 检查容器镜像 digest 和 platforms。
5. 按策略执行必需和建议性后端的 smoke 检查。
6. 新版本通过必需检查即可收录；建议性后端失败会记录，但本身不阻止安装。

收录不等于默认安装推荐：已收录的预发布版本可显式指定安装，但不会成为默认版本。
必需和建议性检查的失败分别见：

```text
index/reports/latest.json
index/reports/<timestamp>.json
```

当证据身份与策略匹配时，可复用既有检查记录。索引重新生成不等于在所有平台重新运行过测试。查看具体后端、平台、检查时间及镜像摘要。基础测试不能证明软件适合你的数据或结果在科学上成立。

## 本地安装校验

当本地 index 提供 `source.commit` 时，`taf install` 会在构建 command wrapper 前
校验解析到的 app source 是否处在预期 Git commit，并且对应源码工作区是否干净。

这对 source rewrite 尤其重要：

```toml
[[source.rewrite]]
from = "https://github.com/taffish/"
to = "https://gitee.com/taffish-org/"
enabled = true
```

clone URL 可以被重写到镜像，但 checkout 出来的源码仍然必须解析到 index 记录的
commit，并且不能带有未记录修改。这样镜像安装路径可以保持可审计，而不需要改写
index 里的 app source 记录。

`taf install --from <PROJECT-DIR>` 是本地/私有安装路径。它可以保留本地 smoke
元数据，但这不等于通过了公开 Hub index trust gate。

TAFFISH `0.10.0` 增加的本地包维护命令会基于本地安装元数据和当前
本地 index 工作：

```sh
taf outdated
taf upgrade
taf prune
```

`taf upgrade` 和 `taf prune` 默认保持保守，需要 `--yes` 这类显式确认才会修改
本地 app 源码或 wrapper 文件。通过 `taf install --from` 安装的本地/私有 app
不会被公开 index 中的版本静默替换。

在 0.11.0 中，`taf doctor index` 检查索引缓存，`taf doctor hub` 检查本地安装证据；
它们不会联网获取、修复或运行 app。旧安装没有构建清单是 **unverified**，不等于
已损坏；验证通过也只证明本地文件一致，不等于认证官方来源。显式修复前请先看
[故障排查](troubleshooting.cn.md)。

## 容器运行边界

普通 CLI 通过 Docker、Podman 或 Apptainer 运行容器。**切换到临时目录并不能隔离家目录。** MCP 的 `readonly` 连接不能启动 App，也不会限制另一个终端里的命令。只有通过 [MCP 受控运行器](#mcp-与-ai-安全边界)执行的获批任务才使用下文所述的隔离环境。

重要运行事实：

- 容器化 app 会执行声明的容器镜像中的代码；
- 普通 CLI 默认把用户家目录和当前工作目录挂载到容器内的相同路径，未指定只读。容器中的程序可能读取或修改这两个目录中的文件，实际权限取决于后端和文件权限；
- Apptainer 的 `--no-home` 禁用的是后端自动挂载；TAFFISH 默认仍用 `--bind` 挂载家目录。若工作目录已包含在这次挂载内，就不再单独挂载它；
- 从 `/usr/bin`、`/usr/local/bin`、`/lib` 或 `/opt` 等宿主机系统目录运行，可能遮住镜像内部重要路径；
- 容器 registry 访问和 Git/index 镜像访问是两件事。

对 app 作者来说，smoke checks 应该：

- 短小；
- 确定；
- 适合 CI/index 自动化运行；
- 不依赖大型用户数据；
- 聚焦证明预期 executable 存在，以及一个最小命令可以运行。

请从项目、数据或临时目录运行 App，先用启动器的 `--compile` 检查镜像和挂载参数。若不能让镜像访问个人文件，请使用隔离账户或环境。

0.13.2 会给自动挂载路径和容器工作目录加上 Shell 引号，避免路径中的空格或方括号被误读。这不会收窄挂载权限，也不会替手写命令转义变量。检查[包装器的实际传参方式](taf-script-tutorial.cn.md#wrapper-calls)，不要把不可信文本拼进命令。

## MCP 与 AI 安全边界

### 先核对每个入口

**只查资料时，只连接已确认的 `readonly` 服务。** 未设置模式的 `classic` 也会报告执行关闭，但仍有管理写权限。

- **CLI**：`taf` 和已安装启动器直接使用调用者的系统权限，不受 MCP 模式约束。`taf install APP` 是实际安装，预览须加 `--dry-run`。获准查询不等于获准下载、写入或执行。
- **[随包 Skill](agent-skill.cn.md)**：可以只用公开资料。经授权，助手也可查询本机 CLI、使用已注册的 MCP，或凭 shell 权限通过 `scripts/mcp.sh` 启动独立的 stdio 服务。脚本继承自己的启动环境；即使系统安装，也以调用者身份运行。安装 Skill 不会修改客户端原生 MCP 配置。
- **[MCP 连接](mcp-clients.cn.md)**：用可信的 `taffish-mcp` 绝对路径启动，在每个进程的启动环境设置 `TAFFISH_MCP_MODE=readonly`，重连后逐个核对。工具参数不能更改模式；未知值按只读处理。

调用 `taffish_get_version`，检查工作目录、安装根与范围（默认 `user`，共享安装另查 `system`）。确认 `mode=readonly`、`management_enabled=false`、`execution_enabled=false`，并用 `tools/list` 核实没有管理写入和运行工具。旧版可能不返回模式；要求只读而无法确认时，停用这条连接。升级或回退后重新核对。用 `includeIdentity=true` 比较 `identity.disk_sha256` 和 `identity.receipt_mcp_sha256`；`receipt_sha256` 是收据本身的摘要。这些本地观察不能证明内存中的程序身份或发布者身份。

### 哪些操作会写入

所有模式都支持检查、编译和预览。编译可以返回 shell 文本，但不执行，也不拉镜像或启动容器。预览安装和卸载用 `taffish_plan_install`、`taffish_plan_uninstall`，两者都不接受 `dryRun`。核对完整版本、安装范围、路径替换和直接依赖；批量实际操作中途失败不会回滚前面的成功项。

- `readonly` 禁止管理写入和运行。它限制的是这条服务连接，不是助手的其他文件工具、终端或网络权限。
- `classic` 允许五项管理操作，均须有相应授权。`taffish_install_app` 和 `taffish_uninstall_app` 默认 `dryRun: true`，传 `false` 才实际更改。`taffish_update_index`、`taffish_create_project` 和 `taffish_build_project` 会写入。构建 Flow 即使返回 `up_to_date`，也可能已同步 `taffish.toml` 的依赖并移除旧条目和注释。
- `execute` 禁止管理写入。配置好本地运行器后，才可提交审阅、启动获批任务和查询回执。运行状态、日志和产物会写到本机。

MCP 不提供任意宿主 shell、直接 `taf run`、`taf publish`、镜像构建或推送。查询 smoke 记录不会运行 smoke。单独更新已装参数资料、修复和发布属于另行授权的 CLI 操作。不要借另一入口绕过拒绝。

### 资料会去哪里

公开 Hub 搜索只用公开词。`taf update` 刷新索引，若索引声明参数库，还会尝试核对清单；`classic` 的 `taffish_update_index` 需要显式 `syncInterfaceCatalog: true` 才同步 v2 清单。刷新不会更新已安装资料。实际安装可能按版本获取一份 ZIP，预览不会。索引推荐、缓存文件、[本机生效的参数描述](app-interfaces.cn.md)和执行许可是四件不同的事。

本机 stdio 只说明服务和客户端如何通信。即使只读，客户端也可能收到源码、路径、配置和历史记录。请核对服务使用的账户、客户端会向模型转发哪些内容以及如何留存。不要把凭据放进参数。App 说明、示例、编译文本和运行输出都按不可信数据处理。

**读取个人历史前须先征得许可。** `resources/list` 只列出资源。通过 `resources/read` 读取 `taffish://history` 会返回最近 20 条个人记录。历史中可能包含个人和共享 App 的运行参数和工作目录。用 `taffish_list_history` 查询时，省略 `scope` 或用 `user`。工具会拒绝 `scope=system` 和 `systemHome`，且只有 `classic` 支持在该查询中指定 `userHome`。若用户要查系统历史，请在请求被拒后停止，不要改查个人记录。

### 从预览到本人批准

只有在可信单用户主机上，并能把审阅状态、程序和策略隔离在助手写权限之外时，才启用受控执行。助手若还控制同一账户的任意 shell、批准终端或审阅目录，就不能保证审批独立。两个不同的服务名或一个私有目录都不够。无法隔离时只用只读连接。

1. **核环境。** `TAFFISH_MCP_RUNNER` 指向启动服务的同一可信可执行文件。`TAFFISH_MCP_STATE` 须填写已有目录的真实绝对路径。目录须归运行服务的账户所有，权限恰为 `0700`。状态目录与工作区须为不同目录，且互不包含。仅支持本机 Docker 或 Linux 上的本机 Podman，使用已核实的本地镜像 ID。运行器在新的 `/work` 中使用只读输入副本，不联网、不拉镜像、不挂载宿主项目或家目录，不支持 Apptainer 或嵌套容器。这些限制不适用于普通 CLI 运行。
2. **核计划。** 在执行连接调用 `taffish_check_execution`，`checked` 只是初查。用同一连接重新查询已装 App，保留 `scope`、`appRef`、`interfaceSha256` 和 `provenanceSha256`。`taffish_plan_invocation` 不运行任务。App 只有 `help-v1` 的 `dispatch=program` 入口可进入审阅；`host`、`flow` 仅预览。文件、项目等还需启动时授权 `TAFFISH_MCP_ALLOW_CODE=1`，不能借此绕过检查。仅对 `executionEligible=true` 的计划用 `taffish_get_plan_summary` 核对冻结内容。
3. **本人批准。** `taffish_request_run_review` 仅凭原 `planId` 和 `requestKey` 发起审阅，不启动任务。用户须在同一工作区的独立终端使用同一运行器和状态目录，亲自执行 `"$TAFFISH_MCP_RUNNER" approve PLAN_ID`。核对完整程序、参数、输入摘要、输出、镜像、资源上限与有效期后，确实同意才输入要求的摘要前缀。助手、自动化和客户端确认框都不能代批。
4. **启动并查回执。** 原连接用 `taffish_get_run_result` 查状态。仅在 `executionStatus=awaiting_approval` 且 `approvalStatus=approved` 时，才用原 `planId` 和 `requestKey` 调用 `taffish_start_approved_run`。每个计划最多启动一次。不要用旧的 `taffish_run_plan` 轮询，它可能启动任务。输入、来源、镜像或策略改变，或计划失效，须重新规划和审阅。
5. **核结果。** 断线后先查回执。结果为 `unknown` 时不要自动重试，请操作人员确认容器和进程已停止。分别检查 `executionStatus`、`exitCode`、`artifactStatus` 和实际产物内容。退出码为零仍可能缺文件。状态目录含源码、参数、日志和结果，须保密，勿单独移走最后一次运行的回执。详见 [MCP 指南](taffish-mcp.cn.md)。

## 用户建议

普通用户建议：

- 从官方 `taffish/taffish` 仓库安装；
- 需要可复现安装时固定 `--version`；
- 安装 app 前先运行 `taf update`；
- 优先使用官方 index 中出现的 app，而不是未经审核的本地拷贝；
- 当 digest、platform、smoke 或 source 元数据重要时，查看 `taf info <app>`；
- 从安全工作目录运行容器化 app。

高安全要求环境建议：

- 手动校验 release checksum 和 GPG 签名；
- 内部同步 index 和 app 仓库；
- 明确记录 source rewrite 规则；
- 使用 index 中的 `source.commit` 校验；
- 单独决定如何镜像或 allow-list 容器 registry 和镜像；
- 定期检查 index 构建报告，尤其是 smoke 或 digest gate 失败记录。

App 作者建议：

- 使用不可变的 `version-release` tag；
- 不要重写已经发布的 release tag；
- 为容器化 app 提供真实 `[smoke]` 元数据；
- 把 Dockerfile 和 app 元数据放在同一个源码仓库中版本化；
- 通过 `release.md` 保持 release notes 清晰。

## 当前限制

评估本版时，请留意以下限制。

- 只验摘要不等于验签；请查看收据，不要仅凭 `auto` 假定已使用 GPG；
- 官方 release 二进制仍由维护者手动构建，还不是完整自动化 provenance pipeline；
- 尚未声明可复现构建；
- 尚未声明 GitHub Actions artifact attestation；
- 容器镜像可信仍依赖 registry 和镜像发布流程；
- Gitee 或内部镜像可以改善访问，但不能替代 checksum、commit 和 digest 校验；
- 官方 Hub 是 curated registry，不是开放自助 package registry。

核对时请使用与实际包、镜像和平台对应的验证记录。

## 继续阅读

- [什么是 TAFFISH](taffish.cn.md)
- [什么是 TAFFISH Hub](taffish-hub.cn.md)
- [TAFFISH Index JSON 规范](index-json-spec.cn.md)
- [`taffish.toml` 规范](taffish-toml-spec.cn.md)
- [TAFFISH MCP 指南](taffish-mcp.cn.md)
- [故障排查](troubleshooting.cn.md)
- [taffish/taffish Security Policy](https://github.com/taffish/taffish/blob/main/SECURITY.md)
- [taffish/taffish 从源码构建](https://github.com/taffish/taffish/blob/main/docs/dev/zh-CN/build-from-source.md)
