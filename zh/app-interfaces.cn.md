# App 参数、用法与 Interface

[English](../en/app-interfaces.en.md) | [中文](app-interfaces.cn.md)

想查一条命令，先选**实际使用的完整版本**。在 [Hub](https://taffish.github.io/zh/) 看公开用法；在本机用 `taf which` 核对安装。本文的参数资料命令适用于 TAFFISH 0.13.2。先看[快速开始](quick-start.cn.md#install)。旧版：[0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/app-interfaces.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/app-interfaces.cn.md)。

## 从一个参数查到一条命令

1. 在 Hub 搜索 `scanpy`，打开 [1.13.1-r1](https://taffish.github.io/zh/apps/scanpy/1.13.1-r1/)。在常见用法中按任务查，或者从命令与参数查某个选项。
2. 先看入口、输入、适用条件，再看示例、输出和可能改写的文件。入口决定运行哪个命令；同一入口有多种用法。示例值是参考，不是默认值。
3. 在生成器试填，检查开关、必填项、互斥条件和引用方式。换成自己的路径，核对标准输入、重定向和现有输出文件。额外组合或手工改写后，原用法的结果说明未必适用。网页草稿不会访问本地文件，也不代表已经运行过。
4. 复制前对照本机 `taf which scanpy 1.13.1-r1 --json`。遇到不同版本或描述摘要时，先确定要复现的是哪一份。复现记录可从[该版导读](https://taffish.github.io/ai/scanpy/1.13.1-r1/reproduce.md)开始。

例如，要查看可用的数据集，确认已安装上面这版后，可先预览包装器：

```sh
taf-scanpy-v1.13.1-r1 --compile scanpy-prepare-datasets --list-datasets
```

`--compile` 紧跟启动器名。不要在它前面加 `--`，否则会进入运行分支。检查生成的 Shell 是否保留了程序名和选项。要核对参数组合，可用 [MCP 按类型规划](taffish-mcp.cn.md#app-values)。这里的 `listDatasets` 传布尔值 `true`。预览不会运行工具；移到 Flow 或 MCP 时另查[包装器参数](taf-script-tutorial.cn.md#wrapper-calls)。

## 三个版本号，各管一件事

| 例子 | 固定的内容 |
| --- | --- |
| `1.2.3` | 上游软件版本。 |
| `1.2.3-r2` | TAFFISH 对这个版本的第 2 个包装修订，包含入口和运行设置。 |
| `rev-3` | 仅对上述完整发行版适用的第 3 份参数描述修订。修正说明可以不重建 App。 |

`docs/interface.cwl` 是英文 `help-v1` 结构化描述。入口、参数类型、绑定、规则、代表性用法和副作用按该版记录；即使标为 `ready` 也可能声明部分覆盖。原版命令帮助仍有用。描述修订既不选择软件，也不改变包装命令。

<a id="pin-release"></a>

## 先选软件，再看资料来源

假设记录只写了 gget 的上游版本 `0.30.8`。要查这版有什么参数资料，先在当前索引中[确定包装修订](quick-start.cn.md#pin)。本例使用个人范围。系统范围的每次查询都要加 `--system`。

```sh
taf info gget 0.30.8 --compact --json
```

若已收录的对应修订只有 r1 和 r2，`version_id` 会是 `0.30.8-r2`，即使推荐的 `latest` 已是 `0.30.9-r1`。这个选择无法证明旧分析当时使用了 r2。若原始记录还保留了带版本的命令，请以那条命令为准。

把原始 `version_id` 记入复现记录。从 0.13.1 起，用[精简查询](index-json-spec.cn.md#compact-query)返回的 `selector` 再查该版，也可将它传给 MCP 的 `version`。本例中是 `0.30.8-r2`。若原始 ID 是 `v1.2.3-r1`，选择器是 `vv1.2.3-r1`，因为开头的一个小写 `v` 会被当作标签前缀。**省略 `--compact` 才能看到完整的[索引绑定](index-json-spec.cn.md#interface-source)。**

```sh
taf info gget 0.30.8-r2 --json
```

如果结果为 `"interface": null`，说明这份索引未为该版推荐结构化资料。使用 0.13.0 时直接查完整记录。下列版本说明三种情况，实际推荐会随索引更新而变化。

- [gget 0.30.9-r1](https://taffish.github.io/ai/gget/index.json)：`bundled`，核对 App 发行提交中的描述。
- [AGAT 1.7.0-r1](https://taffish.github.io/ai/agat/index.json)：`catalog`，按 Index 固定提交仅取该修订的 `interface.zip`，核验描述和审核记录。即使 App 自带旧描述，也按本版绑定选取。
- [FastQC 0.12.1-r1](https://taffish.github.io/ai/fastqc/index.json)：若本版无资料，仍可安装，运行 `taf-fastqc-v0.12.1-r1 --help` 查看包装帮助。不要把其他版本的参数当成本版事实。

## 核对和单独更新说明

以下示例假设已在同一范围运行 `taf update` 并安装 AGAT 1.7.0-r1。从 0.12.0 升级过来且保留了旧 App 时，也可以直接核对。尚未安装时先用 `taf install --dry-run agat 1.7.0-r1` 看计划，决定安装后去掉 `--dry-run`。实际安装会写入 App 和依赖，并可能按需下载资料。

```sh
taf info agat 1.7.0-r1 --json
taf which agat 1.7.0-r1 --json
taf outdated --json
taf upgrade --interfaces agat 1.7.0-r1
```

- `info` 查该版的索引推荐。核对 `interface.source` 和 `interface.revision`。随包版的 CWL 摘要在 `interface.sha256`。Catalog 版用 `interface.members["interface.cwl"].sha256`，此时 `interface.sha256` 是 ZIP 摘要。
- `which` 只读本地安装。先看 `interface.status` 与 `interface.reason`。状态为 `ready` 时，用 `interface.revision` 和 `interface.sha256` 对照同一包装版本的推荐修订和 CWL 摘要。`interface.provenance_sha256` 单独标识来源记录。
- `outdated` 在 `items` 中报告软件状态。在 `interfaces` 中按 `name` 和 `version_id` 找到本版，对比已启用的 `active` 和推荐的 `recommended`。对于 Catalog 资料，`cached` 表示 ZIP 的缓存情况，`requires_fetch` 表示更新资料是否还需取件。即使软件状态为 `current`，已安装的旧版也可能有新资料。
- 最后一行离线预演，也可写作 `taf upgrade --interfaces taf-agat-v1.7.0-r1`。若有更新且决定启用，运行 `taf upgrade --interfaces agat 1.7.0-r1 --yes`，再重复 `which`。软件版本、启动器和依赖不变。

要连同历史版本一起检查，用 `taf upgrade --interfaces --all-installed --json`。在 `taffish.interface-upgrade/v1` 的 `items` 中用 `package_name` 和 `version_id` 定位，再看 `status` 和 `reason`。注意 `taf outdated --json` 的 `interfaces` 使用 `name` 表示包名。预演中的 `would-update` 表示可以尝试更新，`current` 表示无需变更。确认后加 `--yes` 才可取件和启用。执行结果中的 `updated` 表示已更新，`skipped` 表示跳过。出现 `failed` 时命令退出码为 1，已成功的更新保留。

`taf update` 刷新索引并尝试核验清单，保留已启用的资料。普通安装遇到已装版本时不会自动刷新资料。`taf upgrade` 默认预演软件升级。本体确实损坏时再走[修复](troubleshooting.cn.md)。

## 离线及异常情况

已启用的描述可以离线读取，包括用[本机 MCP](taffish-mcp.cn.md)按入口查参数。离线读取描述不代表已缓存镜像、依赖和输入。私人 `--from` 安装只用自身随包资料。自建离线镜像须保留同一次索引和相应的 `interface-catalog/<commit>/` 目录；任意 HTTP 镜像不能自动提供受信任的补库来源。

- 若已安装 FastQC 0.12.1-r1，且索引明确记录 `"interface": null`，单版预演 `taf upgrade --interfaces fastqc 0.12.1-r1` 会报告 `missing`，退出码为 1。批量预演会跳过该项。软件仍可使用。
- 若索引已保存但清单暂时不可达，命令会发出警告。完整的索引绑定仍可用于按需核验这份 ZIP。清单摘要不符或条目冲突会阻止采用相应资料。核对来源后重新运行 `taf update`。
- 资料缺失或核验失败时，已成功的 App 安装及已核实的现用资料保留。更新会拒绝降低修订号或用同一修订号替换成不同正文。
- 在 0.13.0 上遇到含小数的有效描述（如部分 BEDTools 或 BEDOPS 版本）被误报异常时，先用 0.13.1 或更新版本重新运行 `taf which` 和 `taf doctor` 核对，再判断是否需要修复。
- `taf which` 报告安装记录异常时，检查安装收据。遇到 `inspection-failed`，先检查安装范围、路径和读取权限，再重试。检查完成后才能判断该范围是否装有这一版。
- 报告错误时附完整版本、入口、修订、摘要、可公开的最小示例、预期与观察差异。可从 [Hub 的反馈入口](https://github.com/taffish/taffish.github.io/issues)说明是网页展示还是原文问题。移除私有路径、凭据和数据。

[返回文档首页](../README.cn.md)
