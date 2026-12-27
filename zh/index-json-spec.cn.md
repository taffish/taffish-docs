# TAFFISH Index JSON 规范

[English](../en/index-json-spec.en.md) | [中文](index-json-spec.cn.md)

TAFFISH Hub 用同一份索引生成网页和分发软件。`taf update` 获取索引，`taf info` 和 `taf install` 读取所选范围的本地快照。本文按 TAFFISH 0.13.2 解释客户端行为。旧版请查 [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/index-json-spec.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/index-json-spec.cn.md)。

当前 schema version：

```text
taffish.index/v1
```

## 目录

- [文件位置](#文件位置)
- [顶层结构](#顶层结构)
- [`counts`](#counts)
- [`packages`](#packages)
- [选择软件版本](#select-release)
- [精简查询与再次选版](#compact-query)
- [逐版参数资料](#interface-source)
- [version record](#version-record)
- [meta](#meta)
- [metadata overrides](#metadata-overrides)
- [container、smoke 与 trust](#containersmoke-与-trust)
- [`commands`](#commands)
- [`repositories`](#repositories)
- [`warnings`](#warnings)
- [构建报告](#构建报告)
- [依赖语义](#依赖语义)
- [upstream 省略规则](#upstream-省略规则)
- [兼容性原则](#兼容性原则)

## 文件位置

`taffish-index` 仓库生成：

```text
index/index.json
index/packages/<package>.json
index/commands/<command>.json
index/reports/latest.json
index/reports/<timestamp>.json
```

用户默认下载：

```text
https://raw.githubusercontent.com/taffish/taffish-index/main/index/index.json
```

从 TAFFISH `0.2.0` 开始，`taf` 可以从运行时配置读取其他 index URL，也可以用
`taf update --url <INDEX-URL>` 做一次性覆盖。镜像 index 应该保留相同 schema 和
canonical source records。仓库 URL 重写属于本地 `taf` 配置，不属于 index schema
本身。

`index/index.json` 是完整索引。包分片直接包含该包的记录。要解析分片中的参数库绑定，还需从同一提交的完整索引取得 `interface_source`。

`taf update` 接受本地路径、`file://` 和 HTTP(S) 地址。它校验主索引，保存快照，再替换所选范围的 `index/current.json`。主索引校验失败时退出 1，旧索引保留。主索引保存成功后，若可选的参数库清单同步失败，命令会向标准错误输出警告，退出码仍为 0。此步骤不下载逐版 ZIP。

## 顶层结构

主索引必须是单份 UTF-8 JSON 文档，最大 128 MiB。根对象须包含值为 `taffish.index/v1` 的 `schema_version`，以及对象类型的 `packages` 和 `commands`。`taf update` 拒绝任意层级的重复键，包括转义解码后相同的键。下例也列出了官方索引附带的统计和来源字段。

```json
{
  "schema_version": "taffish.index/v1",
  "generated_at": "2026-05-08T00:00:00Z",
  "organization": "taffish",
  "counts": {},
  "packages": {},
  "commands": {},
  "repositories": {},
  "warnings": []
}
```

字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `schema_version` | string | index schema 版本。 |
| `generated_at` | string | UTC 生成时间。 |
| `organization` | string/null | 被扫描的 GitHub 组织。 |
| `interface_source` | object，可选 | [已核验的参数库快照](#interface-source)。 |
| `counts` | object | 统计信息。 |
| `packages` | object | package 索引。 |
| `commands` | object | command 到 package 的索引。 |
| `repositories` | object | repository 到 package 的索引。 |
| `warnings` | array | 构建时警告。 |

## `counts`

```json
{
  "packages": 12,
  "versions": 27,
  "commands": 12,
  "repositories": 12,
  "warnings": 0,
  "failed": 0,
  "advisory_failed": 0,
  "latest_advisory_failed": 0,
  "historical_advisory_failed": 0,
  "rejected": 0
}
```

字段：

- `packages`：package 数。
- `versions`：version record 总数。
- `commands`：command 数。
- `repositories`：仓库数。
- `warnings`：警告数。
- `failed` 统计写入构建报告的必需检查失败。
- `advisory_failed` 是 `latest_advisory_failed` 与 `historical_advisory_failed` 之和。前者包括当前候选及无法归类的建议性检查失败，后者记录已被后继版本取代的历史失败。
- `rejected` 统计维护者明确排除的发行版。

## `packages`

`packages` 是一个 object，key 是 package name。
下例只保留选版所需的主要字段。包、版本和命令示例取自[同一份索引快照](https://github.com/taffish/taffish-index/blob/c64f2014d256c5b85c9ad464350657b462a2d65d/index/packages/blast.json)。`latest` 是快照生成时的推荐版本，查询时请以本地索引为准。

```json
{
  "blast": {
    "name": "blast",
    "latest": "2.17.0-r1",
    "repository_url": "https://github.com/taffish/blast",
    "command": {
      "name": "taf-blast"
    },
    "versions": {
      "2.17.0-r1": {
        "name": "blast",
        "version": "2.17.0",
        "release": 1,
        "version_id": "2.17.0-r1",
        "command": {"name": "taf-blast"}
      }
    }
  }
}
```

package entry 字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | package name。 |
| `latest` | string 或 null | 按包名查询或安装时的默认推荐。有值时须指向 `versions` 中已有的 ID。`null` 表示没有推荐。 |
| `recent_version`、`recent_at` | 可选，string 或 null | 已收录版本中最近发布的版本及其已知发布时间，不是安装推荐。 |
| `repository_url` | string | app GitHub 仓库。 |
| `command.name` | string | 命令基础名。 |
| `versions` | object | version id 到 version record 的映射。 |

<a id="select-release"></a>

## 选择软件版本

`taf info` 和普通索引安装 `taf install`（含 `--dry-run`）依次按包名、命令名、带版本号的启动器名查找目标。

| 查询 | 采用的发行版 |
| --- | --- |
| `taf info gget` | 包的 `latest`。若为空，须显式指定版本。 |
| `taf info taf-gget` | 优先用 `commands["taf-gget"].version`。该字段缺失或为 `null` 时用包的 `latest`。 |
| `taf info gget 0.30.8` | 在 `version` 原文完全相同的记录中取 `release` 数值最大的一版。包括已收录的预发布，即使 `latest` 为空也适用。 |
| `taf info gget 0.30.8-r1` 或 `taf info taf-gget-v0.30.8-r1` | 固定该完整 ID。给带版本号的启动器另传冲突 ID 会报错。 |

指定版本无匹配时不会回退。完整 ID 的语法优先。若上游版本恰好叫 `1-r2`，查它的第一个包装修订要写 `1-r2-r1`。按上游版本查询时保留大小写和开头的 `v`。单独传入完整 ID 时，开头一个小写 `v` 会当作标签前缀去掉。索引键为 `v1.0-r1` 时，选择值应写成 `vv1.0-r1`。

若第二项既能匹配上游版本又是独立目标，请分开查询或使用带版本号的启动器名。依赖、本地查询、修复、卸载和 MCP 指定具体版本时须精确到包装修订。本地命令别名可能指向另一个已安装版本。

<a id="compact-query"></a>

## 精简查询与再次选版

从 0.13.1 起，`taf search` 和 `taf info` 支持 `--compact`。单独使用时显示简短文本，加 `--json` 可读取下表中的字段。省略 `--compact` 时保留原有 JSON 结构。精简结果是 CLI 的输出，索引文件仍使用 `taffish.index/v1`。

```sh
taf search "quality control" --limit 3 --compact --json
taf info gget 0.30.8 --compact --json
```

| 查询 | 结构 | 字段 |
| --- | --- | --- |
| `search` | 数组，无匹配时为 `[]` | `name`、`command`、`kind`、`version_id`、`summary`、`matched_fields` |
| `info` | 单个目标为对象，多个目标为数组 | `name`、`command`、`kind`、`version_id`、`summary`、`latest`、`selector`、`versions` |

第一行按用途查找，最多返回三项。`matched_fields` 只列命中的 [`meta` 字段](#meta)。仅包名命中时它可以为空。推荐记录缺失或身份不符时，只检索包级字段，`version_id` 为 `null`。两条命令的 `summary` 优先取 `meta.summary`，为空时取 `meta.description`。摘要最多 160 个字符（含截断时的 `…`），无文本时为 `null`。要核对来源提交、镜像或参数资料绑定，请去掉 `--compact`，用 `taf info --json` 查看完整记录。

第二行选择 gget 的一个具体发行版。假设 `versions` 包含 `0.30.9-r1`、`0.30.8-r2`、`0.30.8-r1`，且 `latest` 为 `0.30.9-r1`，这次选中的 `version_id` 就是 `0.30.8-r2`。**记录和依赖声明保留原始 `version_id`，再次查询或预演安装时传入 `selector`。** 例如 `taf info gget 0.30.8-r2`。

两者通常相同。若 ID 以小写 `v` 或 `-` 开头，或形似带版本号的启动器，`selector` 会多一个前导 `v`，避免误读。比如 `v1.0-r1` 对应 `vv1.0-r1`，`-2.4-r12` 对应 `v-2.4-r12`。用 MCP 按包名指定版本时，也将这个选择值传给 `version`。

<a id="interface-source"></a>

## 逐版参数资料

选定发行版后，在**同一份快照**中读取 `packages[name].versions[version_id].interface` 和顶层可选字段 `interface_source`。两者是 `taffish.index/v1` 的增补，旧客户端可以忽略。资料是否可用不影响软件选版。

| 版本记录中的值 | 读取方式 |
| --- | --- |
| `source: "bundled"` | 在 App 自己的仓库和 `source.commit` 下核对 `docs/interface.cwl` 的字节数与 SHA-256。 |
| `source: "catalog"` | 从**参数库**的固定提交取 `path` 指向的 ZIP。先核对整包 `bytes`、`sha256`，再分别核对 `members["interface.cwl"]` 和 `members["review.json"]`。 |
| `null` | 本次索引确认两个来源均无资料。 |
| `{"status":"unknown"}` 或 `{"status":"conflict"}` | 尚未核实或证据冲突，均不据此改选其他修订。 |
| 字段缺失 | 旧记录。Core 只检查随包文件，不等于已确认缺件。 |

`interface_source` 固定 `repository` 为 `https://github.com/taffish/interface-catalog`，并指定 `schema_version: 2`、`profile: "help-v1"`、40 位提交号 `commit` 和 `manifest`（`path`、`bytes`、`sha256`）。官方索引另记 `ref`、`version`（main 为 `null`，标签为标签名）及 `committed_at`。所有文件按完整提交号定位。单独的旧 `interface_catalog` 指针不提供 v2 资料，不能与新字段混用。

校验参数库时，按以下顺序检查。

1. 核对清单 `catalog.json`（最多 16 MiB）。按规范仓库 URL、包名、完整版本、命令和 **App 发行提交号**精确匹配条目。将绑定的 `revision` 与条目的 `description_revision` 对照。
2. 只取指定修订的 ZIP（最多 8 MiB）。例如 `entries/bio/tools/agat/1.7.0-r1/rev-1/interface.zip` 中，`entries/` 和包名之间须至少有两级分类目录，缺少一级会报 `location`。解压前核对 ZIP 原始字节数与 SHA-256。
3. ZIP 根目录应只有 `interface.cwl` 和 `review.json` 两个普通文件，每个最多 32 MiB。分别核对原始字节数及小写十六进制 SHA-256，再核对英文 `help-v1` 描述、`ready` 状态、发行身份和审核记录。

清单暂时无法取得时，完整的索引绑定仍可用于按需核验。已知的清单摘要错误或条目冲突会阻止采用相关资料。同一修订的 ZIP、描述和审核记录均不可替换。

两种绑定的 `revision` 都是正整数，与包装号无关。核对仓库、App、完整版本、命令和 App 发行提交。[Index 生成端](https://github.com/taffish/taffish-index)选择匹配的较高修订；同修订只有 CWL 摘要一致时才优先随包。消费端核验这一份选择，不能把压缩包摘要当作 CWL 摘要。推荐资料和本机资料的对照见 [App Interface 指南](app-interfaces.cn.md)。

## version record

每条记录描述一个具体发行版。以下节选省略了部分元数据和各后端的测试明细。安装时需要 `version`、`release` 和 `command.name`。旧记录选版时可以省略 `name` 和 `version_id`，提供时须与包名键和版本键一致。`taf info --json` 会用已选版本键补齐缺少的 `version_id`，单个目标返回对象，多个目标返回数组。

显式提供 `interface` 时须写全 `name` 和 `version_id`。若来源为 `catalog`，还需保证 `repository_url`、`command.name` 和 `source.commit` 与清单一致。旧记录的 `"release": "1"` 可以通过软件选版，但参数库校验要求 JSON 正整数 `"release": 1`。

```json
{
  "name": "blast",
  "kind": "tool",
  "version": "2.17.0",
  "release": 1,
  "version_id": "2.17.0-r1",
  "tag": "v2.17.0-r1",
  "interface": null,
  "license": "Apache-2.0",
  "repository_url": "https://github.com/taffish/blast",
  "repository_slug": "taffish/blast",
  "command": {
    "name": "taf-blast"
  },
  "runtime": {
    "pipe": true,
    "command_mode": true
  },
  "dependencies": {},
  "platform": {
    "os": [],
    "arch": [],
    "container": "optional",
    "min_cpus": null,
    "min_memory_mb": null
  },
  "meta": {
    "domain": "bio",
    "category": "sequence-search",
    "categories": ["sequence-search", "alignment", "genomics", "proteomics"]
  },
  "paths": {
    "main": "src/main.taf",
    "help": "docs/help.md",
    "dockerfile": "docker/Dockerfile"
  },
  "container": {
    "image": "ghcr.io/taffish/blast:2.17.0-r1",
    "dockerfile": "docker/Dockerfile",
    "image_tag": "2.17.0-r1",
    "image_tag_matches_version": true,
    "digest": "sha256:72ab8be4d4bf3944db9bd74b653a447f85948dff659fedffcaf4a49ac2687421",
    "platforms": ["linux/amd64", "linux/arm64"],
    "platform_digests": {
      "linux/amd64": "sha256:b9097231baa4dab367dbad7e9beb275f9266b5b5c6376c5afe88597b8492b2ee",
      "linux/arm64": "sha256:cc2d3c15e136e893dcbb339e467b15fc00803501d0e31cbcb145d48fb415f74f"
    }
  },
  "smoke": {
    "backend": "docker",
    "timeout": 120,
    "status": "passed",
    "checked_at": "2026-08-28T01:59:52Z",
    "backend_used": "docker",
    "policy_generation": "multibackend-1",
    "platform": "linux/amd64",
    "required_backends": ["docker"],
    "advisory_backends": ["podman", "apptainer"]
  },
  "trust": {
    "status": "passed",
    "checked_at": "2026-08-28T01:56:35Z",
    "policy": "taffish.index/trust-v2",
    "source": "taffish-index"
  },
  "source": {
    "repository": "taffish/blast",
    "ref": "v2.17.0-r1",
    "commit": "079c3933deb8f08433f057f8440bb2a8e038866d",
    "html_url": "https://github.com/taffish/blast/tree/v2.17.0-r1"
  }
}
```

字段说明：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | package name。 |
| `kind` | string | `tool` 或 `flow`。 |
| `version` | string | app version。 |
| `release` | 正整数，旧记录兼容十进制字符串 | 包装修订号。 |
| `version_id` | string | `<version>-r<release>`。 |
| `tag` | string | Git tag，格式 `v<version>-r<release>`。 |
| `license` | string/null | app 包装层许可证。 |
| `repository_url` | string | app 仓库 URL。 |
| `repository_slug` | string | `owner/repo`。 |
| `command.name` | string | command 基础名。 |
| `runtime.pipe` | boolean | 是否支持 pipe。 |
| `runtime.command_mode` | boolean | 是否是 command mode。 |
| `dependencies` | object 或 null | 可选，见[依赖语义](#依赖语义)。 |
| `interface` | object 或 null | 可选，见[逐版参数资料](#interface-source)。 |
| `platform` | object | 平台约束。 |
| `meta` | object/null | 可选，搜索、筛选和展示用发现元数据。 |
| `paths` | object | 项目内路径。 |
| `container` | object/null | 容器信息。 |
| `smoke` | object/null | 容器化 app 的 smoke 元数据和结果。 |
| `trust` | object/null | Hub/index 可信 gate 状态。 |
| `source` | object | App 包装仓库及版本来源。提供 `commit` 时，安装器会在构建前检查实际 Git 提交及工作树是否干净。 |
| `upstream` | object | 可选，上游软件来源。 |

## meta

`meta` 来自 `taffish.toml` 中的 `[meta]` 或索引维护者补充的元数据。Hub 网页用它检索、分类和展示。安装器将它视为可选字段。0.13.0 的本地搜索忽略这些字段。从 0.13.1 起，`taf search` 还检索包的推荐版本中下列六个字段，忽略缺失或类型不符的值，数组中只匹配字符串。要核对历史发行版，请用 [`taf info`](#select-release)。

当前字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `domain` | string/null | 大领域，例如 `bioinformatics`。 |
| `category` | string/null | 主分类 token。 |
| `categories` | array | 用于筛选和浏览的分类 token。 |
| `keywords` | array | 搜索关键词和别名。 |
| `summary` | string/null | 一句话描述。 |
| `description` | string/null | 同一段面向用户的描述，为 Hub 兼容保留。 |

从 TAFFISH `0.8.1` 开始，更简洁的 app 侧字段 `category` 和 `summary` 已被文档化。
`taffish-index` 也兼容更丰富的 Hub 侧别名 `categories` 和 `description`，
并在生成 record 时同时输出两种形式，方便新旧消费者读取。

## metadata overrides

官方 index 维护者可以通过 `metadata-overrides.toml` 为已经发布、已经不可变的
version record 补充元数据。override 只用于展示和发现元数据：`meta` 字段，以及
已经存在 upstream object 的上游归属/引用字段（`license`、`citation`、`doi` 和
`pmid`）。

override 不改变可安装 app 的身份：version id、release tag、source ref、容器镜像
tag、镜像 digest、platform、smoke 结果和 trust record 仍然来自 app 仓库和
index 检查。

新 app release 仍然应该优先把 `[meta]` 和 `[upstream]` 直接写入 `taffish.toml`。
metadata override 主要用于历史 record，或不值得重新发布 app 的 index 侧元数据修正。

## container、smoke 与 trust

`container` 字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `image` | string | 容器镜像引用。 |
| `dockerfile` | string/null | 项目内 Dockerfile 路径。 |
| `image_tag` | string/null | 从 `image` 解析出的镜像 tag。 |
| `image_tag_matches_version` | boolean | 镜像 tag 是否与 `version_id` 一致。 |
| `digest` | string/null | index builder 记录的 manifest-list digest。 |
| `platforms` | array | 镜像支持的平台，例如 `linux/amd64`。 |
| `platform_digests` | object | 可选，platform 到 per-platform digest 的映射。 |

`smoke` 字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `backend` | string | 请求的 smoke backend：`docker`、`podman` 或 `apptainer`。 |
| `timeout` | number | 每条 smoke command 的超时时间，单位秒。 |
| `exist` | array | 应在容器 `PATH` 中存在的可执行命令。 |
| `test` | array | 应以退出码 `0` 结束的命令。 |
| `status` | string/null | 主 index 中通常为 `passed`。 |
| `checked_at` | string/null | UTC smoke 检查时间。 |
| `backend_used` | string/null | index builder 实际使用的 backend。 |
| `policy_generation`、`platform` | string | 采用的检查策略版本和实测平台。 |
| `required_backends`、`advisory_backends` | array | 本轮必需检查和建议性检查的后端。 |
| `backend_results` | object | 按后端记录状态、检查时间、平台、来源提交、镜像摘要和 smoke 输入摘要等证据。 |

官方 index 当前使用的 `trust.status`：

- `passed`：容器镜像摘要、平台检查及必需后端的 smoke 检查均已通过。
- `not_applicable`：非容器 app version，不适用容器 smoke gate。

必需检查失败会阻止新版本进入主索引。建议性检查失败单独报告，仍可收录。判断某后端在某平台是否通过时，核对该后端的 `backend_results` 记录。镜像的 `container.platforms` 只列出支持的平台。当前门槛见 [Index 策略](https://github.com/taffish/taffish-index)。

## `commands`

`commands` 将命令映射到 package 和推荐的 `version`（可以为 `null`）。符合收录与推荐条件的 GitHub Latest 可以比其他版本号低。已知预发布版不作为推荐，但只要已收录，仍可按完整版本 ID 安装。不要从 `recent_version`、`versions` 排序或本机裸命令 alias 反推默认版本。完整选择与回退规则见 [Index 仓库](https://github.com/taffish/taffish-index)。

```json
{
  "taf-blast": {
    "package": "blast",
    "version": "2.17.0-r1"
  }
}
```

`taf info taf-blast` 和 `taf install taf-blast` 通过该映射定位包。`taf search` 搜索包条目及其推荐版本记录。当推荐为空或记录不可用时，它仍可通过包条目找到该包。

## `repositories`

`repositories` 是 GitHub 仓库到 packages 的索引。

```json
{
  "taffish/blast": {
    "repository": "taffish/blast",
    "packages": ["blast"]
  }
}
```

一个仓库通常对应一个 package，但格式允许一个仓库包含多个 package。

## `warnings`

构建 index 时遇到非致命问题，会写入 `warnings`：

```json
[
  {
    "repository": "taffish/example",
    "ref": "v0.1.0-r1",
    "message": "missing docs/help.md"
  }
]
```

警告不会阻止其他合法 app 被写入 index。网页会展示这些 warnings，维护者应定期检查。

## 构建报告

index builder 还会写出 reports：

```text
index/reports/latest.json
index/reports/<timestamp>.json
```

report schema：

```json
{
  "schema_version": "taffish.index.report/v1",
  "generated_at": "2026-05-12T08:00:00Z",
  "organization": "taffish",
  "counts": {
    "failed": 1,
    "warnings": 0
  },
  "failed": [
    {
      "repository": "taffish/my-tool",
      "ref": "v0.1.0-r1",
      "version_id": "0.1.0-r1",
      "stage": "smoke",
      "message": "smoke command failed",
      "image": "ghcr.io/taffish/my-tool:0.1.0-r1"
    }
  ],
  "warnings": []
}
```

`taf update` 和 `taf install` 使用主索引。排查未收录或验证问题时另查报告。多后端报告包含 `policy`、`advisory_failed` 及其当前和历史分组、`rejected` 等字段。`interfaces` 汇总本轮参数资料处理情况，查单个发行版时以该版的 `interface` 为准。

## 依赖语义

无依赖：

```json
{
  "dependencies": {}
}
```

单版本依赖：

```json
{
  "dependencies": {
    "taf-dep-tool": "0.1.0-r1"
  }
}
```

多版本依赖：

```json
{
  "dependencies": {
    "taf-x": ["0.1.0-r1", "0.1.0-r2"]
  }
}
```

省略 `dependencies`、写为 `null` 或 `{}` 均表示无依赖。依赖值为数组时，数组须非空，每一项都要满足。安装器递归处理依赖并检查循环。

单个目标的依赖值为 `null`、`"latest"`、`"*"` 或 `""` 时，安装器请求该目标的默认版本。没有默认推荐时，须指定完整版本 ID。官方 Flow 应使用含包装修订号的完整 ID 锁定依赖。

## upstream 省略规则

如果 `taffish.toml` 没有提供任何有效 upstream 字段，则 version record 中不出现 `upstream`。index metadata override 只能在 upstream object 已经存在后补充上游归属/引用字段。

有 upstream 时：

```json
{
  "upstream": {
    "name": "CD-HIT",
    "type": "github",
    "url": "https://github.com/weizhongli/cdhit",
    "homepage": "https://github.com/weizhongli/cdhit",
    "repository": "weizhongli/cdhit",
    "version": "4.8.1",
    "license": "GPL-2.0",
    "doi": "10.1093/bioinformatics/bts565",
    "pmid": "23060610"
  }
}
```

消费者不应假设 `upstream` 一定存在。

## 兼容性原则

Index JSON 消费者应该：

- 检查 `schema_version`。
- 允许索引添加未知字段。校验参数库来源和逐版绑定时须严格核对允许的字段。
- 对缺失可选字段保持宽容。
- 把 `meta` 视为可选发现元数据。
- 兼容读取 `category`/`summary` 和 `categories`/`description`。
- 不把缺失 `upstream` 显示成“无来源”。
- 不把依赖数组解释成 alternatives。
- 使用 `source.ref` 和 `source.commit` 追踪 app 自身来源。
- 使用 `upstream` 追踪被包装软件来源。
- 把缺失的 `smoke` 或 `trust` 视为未知/旧元数据，而不是失败证明。
- 把 reports 与主安装 index 分开读取。
