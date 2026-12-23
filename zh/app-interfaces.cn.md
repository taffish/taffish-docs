# App 参数、用法与 Interface

[English](../en/app-interfaces.en.md) | [中文](app-interfaces.cn.md)

想查一条命令，先选**实际使用的完整版本**。在 [Hub](https://taffish.github.io/zh/) 看公开用法；在本机用 `taf which` 核对安装。本文的参数资料命令适用于 TAFFISH 0.13.0。先看[快速开始](quick-start.cn.md#install)。

## 从一个参数查到一条命令

1. 在 Hub 搜索 `scanpy`，打开 [1.13.1-r1](https://taffish.github.io/zh/apps/scanpy/1.13.1-r1/)。在常见用法中按任务查，或者从命令与参数查某个选项。
2. 先看入口、输入、适用条件，再看示例、输出和可能改写的文件。入口决定运行哪个命令；同一入口有多种用法。示例值是参考，不是默认值。
3. 在生成器试填，检查开关、必填项、互斥条件和引用方式。换成自己的路径，核对标准输入、重定向和现有输出文件。额外组合或手工改写后，原用法的结果说明未必适用。网页草稿不会访问本地文件，也不代表已经运行过。
4. 复制前对照本机 `taf which scanpy 1.13.1-r1 --json`。遇到不同版本或描述摘要时，先确定要复现的是哪一份。复现记录可从[该版导读](https://taffish.github.io/ai/scanpy/1.13.1-r1/reproduce.md)开始。

## 三个版本号，各管一件事

| 例子 | 固定的内容 |
| --- | --- |
| `1.2.3` | 上游软件版本。 |
| `1.2.3-r2` | TAFFISH 对这个版本的第 2 个包装修订，包含入口和运行设置。 |
| `rev-3` | 仅对上述完整发行版适用的第 3 份参数描述修订。修正说明可以不重建 App。 |

`docs/interface.cwl` 是英文 `help-v1` 结构化描述。入口、参数类型、绑定、规则、代表性用法和副作用按该版记录；即使标为 `ready` 也可能声明部分覆盖。原版命令帮助仍有用。描述修订既不选择软件，也不改变包装命令。

## 先选软件，再看资料来源

以下为个人安装示例，使用系统安装时，每条命令使用相同的 `--system` 范围。

```sh
taf update
taf info gget
taf info gget 0.30.8
taf install --dry-run gget 0.30.8-r1
```

`taf info gget` 查询本地索引的默认推荐。如果推荐为空，用 `taf list --online --json` 查看该包的 `versions`，再指定版本。只有 `taf info` 和普通索引安装 `taf install`（含 `--dry-run`）支持按上游版本原文选版。若索引同时收录了 `0.30.8-r1` 和 `0.30.8-r2`，第二次查询按包装号选 r2，最后一行则只预演 r1。指定上游版本时也可能选到已收录的预发布。找不到匹配版本会报错。为本机查询、修复、卸载、MCP 或依赖指定具体版本时，请写完整版本 ID。

在 `taf info APP VERSION-ID --json` 中查本版的[索引绑定](index-json-spec.cn.md#interface-source)。以下是不同路径的例子，补库后实际推荐可能变化：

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

要连同历史版本一起检查，用 `taf upgrade --interfaces --all-installed --json`。在 `taffish.interface-upgrade/v1` 结果中逐项查看 `items[].status` 和 `items[].reason`。预演中的 `would-update` 表示可以尝试更新，`current` 表示无需变更。确认后加 `--yes` 才可取件和启用。执行结果中的 `updated` 表示已更新，`skipped` 表示跳过。出现 `failed` 时命令退出码为 1，已成功的更新保留。

`taf update` 刷新索引并尝试核验清单，保留已启用的资料。普通安装遇到已装版本时不会自动刷新资料。`taf upgrade` 默认预演软件升级。本体确实损坏时再走[修复](troubleshooting.cn.md)。

## 离线及异常情况

已启用的描述可以离线读取，包括用[本机 MCP](taffish-mcp.cn.md)按入口查参数。离线读取描述不代表已缓存镜像、依赖和输入。私人 `--from` 安装只用自身随包资料。自建离线镜像须保留同一次索引和相应的 `interface-catalog/<commit>/` 目录；任意 HTTP 镜像不能自动提供受信任的补库来源。

- 若已安装 FastQC 0.12.1-r1，且索引明确记录 `"interface": null`，单版预演 `taf upgrade --interfaces fastqc 0.12.1-r1` 会报告 `missing`，退出码为 1。批量预演会跳过该项。软件仍可使用。
- 若索引已保存但清单暂时不可达，命令会发出警告。完整的索引绑定仍可用于按需核验这份 ZIP。清单摘要不符或条目冲突会阻止采用相应资料。核对来源后重新运行 `taf update`。
- 资料缺失或核验失败时，已成功的 App 安装及已核实的现用资料保留。更新会拒绝降低修订号或用同一修订号替换成不同正文。
- `taf which` 报告安装记录异常时，检查安装收据。遇到 `inspection-failed`，先检查安装范围、路径和读取权限，再重试。检查完成后才能判断该范围是否装有这一版。
- 报告错误时附完整版本、入口、修订、摘要、可公开的最小示例、预期与观察差异。可从 [Hub 的反馈入口](https://github.com/taffish/taffish.github.io/issues)说明是网页展示还是原文问题。移除私有路径、凭据和数据。

[返回文档首页](../README.cn.md)
