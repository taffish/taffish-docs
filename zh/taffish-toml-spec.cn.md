# `taffish.toml` 规范

[English](../en/taffish-toml-spec.en.md) | [中文](taffish-toml-spec.cn.md)

`taffish.toml` 是 TAFFISH app 的核心元数据文件。`taf check`、`taf build`、`taf publish`、`taffish-index` 和 TAFFISH Hub 都依赖它理解一个 app。

本文对应 TAFFISH 0.13.2。工具与 Flow 分别用 `taf new my-tool --tool`、`taf new my-flow --flow` 起步。请区分项目检查、发布要求和 Hub 建议。未列出的字段可能被忽略。旧版规范：[0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/taffish-toml-spec.cn.md) · [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/taffish-toml-spec.cn.md)

本文是字段级事实来源。实际开发流程见 [TAFFISH app 开发者指南](app-developer-guide.cn.md)，
容器实践见 [容器化 app 最佳实践](container-apps.cn.md)，官方 Hub app 精修见
[官方 taf-app 精修手册](taf-app-curation-guide.cn.md)。

## 目录

- [基本原则](#基本原则)
- [`[package]`](#package)
- [`[repository]`](#repository)
- [`[command]`](#command)
- [`[runtime]`](#runtime)
- [`[container]`](#container)
- [`[smoke]`](#smoke)
- [`[dependencies]`](#dependencies)
- [`[platform]`](#platform)
- [`[meta]`](#meta)
- [`[upstream]`](#upstream)
- [Tool 示例](#tool-示例)
- [Flow 示例](#flow-示例)
- [版本与 tag 规则](#版本与-tag-规则)
- [常见错误](#常见错误)

## 基本原则

`taffish.toml` 使用一个小的 TOML 子集：

- section 使用 `[section]`。
- 字符串使用双引号。
- 布尔值使用 `true` / `false`。
- 整数用于 release、CPU 和内存等字段。
- 字符串数组用于多版本依赖等字段。
- 当前项目解析器要求数组写成单行，例如 `test = ["tool --help"]`。
- 容器化 app 应提供低成本、确定性、适合 Hub 自动化运行的 `[smoke]` 检查。

键名不加引号，注释单独成行。不支持行尾注释、表数组、嵌套表、浮点数等完整 TOML 语法。示例片段分别使用，不要重复定义同一键。

项目还需要 `docs/help.md`。`docs/interface.cwl` 的接口字段不写入 TOML。`taf check` 会离线检查已有文件；旧项目缺失或有效模板可以通过。`taf publish`（含预演和只发 tag）要求选定内容中有有效的英文 `help-v1` 描述且状态为 `ready`。明确标出缺口的 `partial` 覆盖可以发布。

## `[package]`

必需。

```toml
[package]
name = "my-tool"
kind = "tool"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"
```

字段：

| 字段 | 类型 | 必需 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | 非空，只允许 ASCII 字母、数字、`-`、`_`，不能以 `-` 开头。 |
| `kind` | string | 是 | `tool` 或 `flow`。 |
| `version` | string | 是 | 上游或流程版本。不能为空，不能包含空格或 tab。 |
| `release` | integer | 是 | TAFFISH 打包 release，必须是正整数。 |
| `license` | string | 否 | 非空的包装层许可证。`taf new` 默认 `Apache-2.0`；发布另需根目录的真实 `LICENSE` 正文。 |
| `main` | string | 是 | 主 `.taf` 文件路径，必须是项目内相对路径。 |

`name` 是 package name，不一定等于命令名。命令名由 `[command].name` 定义。

`kind` 规则：

```toml
kind = "tool"
```

```toml
kind = "flow"
```

封装单个可执行程序或上游工具时使用 `tool`；组合多个 taf app 时使用 `flow`。

## `[repository]`

必需。

```toml
[repository]
url = "https://github.com/taffish/my-tool"
```

字段：

| 字段 | 类型 | 必需 | 说明 |
| --- | --- | --- | --- |
| `url` | string | 是 | App 本身的 Git 仓库地址，不是上游地址。 |

`taf new` 和 `taf check` 只在本地检查地址格式，也可以使用 GitLab 等服务。`taf publish` 目前只接受 GitHub：

- `https://github.com/<owner>/<repo>`
- `git@github.com:<owner>/<repo>`
- `ssh://git@github.com/<owner>/<repo>`

官方 Hub 检查仓库身份，保留实际 GitHub 地址。镜像源通过本机 `[[source.rewrite]]` 配置用于安装，不改项目身份。

## `[command]`

必需。

```toml
[command]
name = "taf-my-tool"
```

字段：

| 字段 | 类型 | 必需 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | app 命令基础名，必须以 `taf-` 开头。 |

构建后的版本化命令格式为：

```text
<command.name>-v<version>-r<release>
```

例如：

```text
taf-my-tool-v0.1.0-r1
```

## `[runtime]`

必需。

```toml
[runtime]
pipe = true
command_mode = true
```

字段：

| 字段 | 类型 | 必需 | 说明 |
| --- | --- | --- | --- |
| `pipe` | boolean | 是 | app 是否适合参与标准输入/输出管道。 |
| `command_mode` | boolean | 是 | 作者声明的命令模式支持情况。 |

`taf new --tool` 默认两个字段都为 `true`，Flow 默认都为 `false`。它们不控制分派。对于 `<taf-app:...>`，包装器解析选项后，如果首个运行参数去掉首尾空格和制表符后非空且不以 `-` 开头，全部实参以空格连接为命令，替换默认主体。

- `taf-my-tool helper-command --help`：执行同一环境中的辅助命令。
- `taf-my-tool -- --help`：保留默认主体，转发选项。
- `taf-my-tool -- sample.fa`：`--` 只结束 wrapper 选项解析，仍会尝试执行 `sample.fa`。要传位置参数用 `taf-my-tool my-tool sample.fa`。

上面是直接执行的写法。编译预览和 Flow 内联调用不加启动器用的 `--`；详见[包装器调用](taf-script-tutorial.cn.md#wrapper-calls)。

## `[container]`

可选。用于容器化 app。

```toml
[container]
image = "ghcr.io/taffish/my-tool:0.1.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"
```

字段：

| 字段 | 类型 | 必需 | 说明 |
| --- | --- | --- | --- |
| `image` | string | 否 | app 使用的容器镜像。 |
| `dockerfile` | string | 否 | Dockerfile 路径，必须是项目内相对路径。 |
| `build_platforms` | string | 否 | 镜像构建平台列表，当前常用 `linux/amd64,linux/arm64`。 |

注意：

- 如果写了 `dockerfile`，文件必须存在。
- 如果写了 `image`，镜像 tag 必须等于 `<version>-r<release>`，主文件须含匹配的静态容器标签。
- 旧字段 `platforms` 是 `build_platforms` 的别名，两者同时出现时必须相同。`taf check` 检查格式；`taf new --docker` 的工作流只支持 `linux/amd64` 和 `linux/arm64`，拒绝空项、重复和不支持的平台，发布清单必须覆盖全部声明平台。
- `taf build --image` 是本地单次构建，不会按 `build_platforms` 构建发布矩阵。

`[container]` 描述镜像元数据。在 `[package].main` 指定的主文件（默认 `src/main.taf`）中写出匹配的运行时标签。

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

## `[smoke]`

声明了 `[container].image` 或 `[container].dockerfile` 的容器化 app 必须提供。
非容器 app 可不提供。

`taf new my-tool --tool --docker` 会创建占位模板：

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["TODO"]
test = ["TODO --help"]
```

运行 `taf check` 或发布前，应替换成真实检查：

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

可以在 smoke 命令中使用嵌套 shell 引号。推荐写法是 TOML 外层使用双引号，shell
片段内部使用单引号：

```toml
test = ["python -c 'import vina, rdkit, meeko, gemmi, prody'"]
```

index parser 支持 `\"` 这类 TOML basic string 转义，但单引号写法通常更容易阅读和审核。

字段：

| 字段 | 类型 | 必需 | 说明 |
| --- | --- | --- | --- |
| `backend` | string | 否 | 推荐 smoke 后端：`docker`、`podman` 或 `apptainer`。默认 `docker`。 |
| `timeout` | integer | 否 | 每条命令的超时时间，单位秒。默认 `60`，必须为正整数。 |
| `exist` | string array | 否 | 应能在容器 `PATH` 中找到的可执行命令名。 |
| `test` | string array | 否 | 应以退出码 `0` 结束的 shell 命令。 |

规则：

- 容器化项目必须定义 `[smoke]`。
- `exist` 和 `test` 不能同时为空。
- `taf check` 对整项去除首尾空白并忽略大小写，仅将 `TODO` 或 `TODO --help` 判为占位。`autodock4 --help` 这样的真实命令不是占位值。此项结构检查不运行命令。
- Hub Index 记录实际 smoke 结果。required 失败阻止新版本收录，advisory 失败单独报告。

## `[dependencies]`

主要用于 Flow。静态调用的依赖应明确声明。

```toml
[dependencies]
taf-dep-tool = "0.1.0-r1"
taf-align = ["1.0.0-r1", "1.1.0-r1"]
```

规则：

- key 必须是 taf command，且以 `taf-` 开头。
- value 可以是字符串，也可以是字符串数组。
- 字符串不能为空。
- 数组不能为空。
- app 不能依赖自己。

语义：

```toml
taf-align = ["1.0.0-r1", "1.1.0-r1"]
```

表示该 flow 需要 `taf-align` 的两个版本都可安装，不表示二选一。

使用裸命令名作键（如 `taf-align`，不加引号）。值通常是完整版本 ID 或 `latest`。可复现流程用完整 ID，不要加 Git tag 的 `v`，也不要用仅含上游版本的查询简写。

- `taf-demo-vv0.1.0-r1` 对应 `taf-demo = "v0.1.0-r1"`，保留版本自身的 `v`。
- 如果版本含 `-v`，提前声明 `taf-demo = "1-v2-r1"` 以确定 `taf-demo-v1-v2-r1` 的拆分。若还声明 `taf-demo-v1 = "2-r1"`，`taf check` 和 `taf build` 都会因歧义失败，保留清单原文。

构建 Flow 命令时，`taf build` 在检查缓存前根据主文件的 `[[taf:...]]` 调用同步 `[dependencies]`。从 0.13.2 起，命令和对应版本都一致时，`taffish.toml` 原样保留。若有变化，构建器重新生成这一节，可能移除过期项和节内注释。它先在同目录写好 UTF-8 文件，保留原权限位，再原子替换原文件。

若检查报未声明的依赖，先核对调用，再构建命令、检查差异并重跑 `taf check`。旧版 Linux/LispWorks 构建可能截断含非 ASCII 文本的清单，见[旧版清单恢复](troubleshooting.cn.md#flow-manifest)。

## `[platform]`

可选。用于描述平台约束，主要服务 Hub 展示和未来安装决策。

```toml
[platform]
os = "linux,darwin"
arch = "amd64,arm64"
container = "required"
min_cpus = 2
min_memory_mb = 4096
```

字段：

| 字段 | 类型 | 必需 | 说明 |
| --- | --- | --- | --- |
| `os` | string | 否 | 逗号分隔的系统列表。 |
| `arch` | string | 否 | 逗号分隔的架构列表。 |
| `container` | string | 否 | `optional`、`required` 或 `forbidden`。默认 `optional`。 |
| `min_cpus` | integer | 否 | 建议最小 CPU 数，正整数。 |
| `min_memory_mb` | integer | 否 | 建议最小内存，单位 MB，正整数。 |

当前 `container` 的含义：

- `optional`：可容器运行，也可能可本地运行。
- `required`：需要容器环境。
- `forbidden`：不应在容器内运行。

## `[meta]`

可选。写明用途和常用别名，让不知道软件名称的人也能找到这个 App。Hub 网页用这些字段搜索、筛选和展示详情。从 0.13.1 起，`taf search` 还会查找本地索引中推荐版本的 [`meta` 字段](index-json-spec.cn.md#meta)。修改工作树中的 TOML 后，要等相应版本被收录、成为推荐版并刷新本地索引，才能这样检索到新描述。

推荐 app 侧写法：

```toml
[meta]
domain = "bioinformatics"
category = "sequence-alignment"
summary = "BLAST+ wrapper for sequence similarity search."
keywords = ["blast", "alignment", "sequence-search"]
```

字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `domain` | string | 大领域，例如 `bioinformatics`、`chemistry`、`machine-learning` 或 `general`。 |
| `category` | string | 更细分的分类 token，例如 `sequence-alignment`。 |
| `summary` | string | 面向用户的一句话描述。 |
| `keywords` | string array | 搜索关键词和别名。 |

默认 `taf new` 骨架刻意不生成 `[meta]`。维护者在准备公开 Hub/index 收录时可以
手动添加。

新的公开 release 应该把发现元数据保存在 `taffish.toml` 中。官方 index 只在补充
已经发布且不可变的历史 record 的 index 侧展示元数据时使用
`metadata-overrides.toml`。

`taffish-index` 也支持 `categories` 和 `description`。它将 `category` 归入 `categories`，缺少非空 `description` 时使用 `summary`，生成的记录兼容两种形式。用 [`taf search sequence-search --compact --json`](index-json-spec.cn.md#compact-query) 查看命中了哪些元数据字段。要核对某一版的实际索引关键词，用 `taf info APP SELECTOR --json` 查看该记录的 `meta.keywords`。

## `[upstream]`

可选，描述上游来源。`license` 是上游许可，与包装层许可独立。`repository` 和旧别名 `repo` 如同时存在必须相同。示例仅演示字段，不保证镜像可用；按实际版本核实来源、许可和引文，不填猜测值。

```toml
[upstream]
name = "CD-HIT"
type = "github"
url = "https://github.com/weizhongli/cdhit"
homepage = "https://github.com/weizhongli/cdhit"
repository = "weizhongli/cdhit"
release_url = "https://github.com/weizhongli/cdhit/releases"
docker_image = "quay.io/biocontainers/cd-hit:4.8.1"
version = "4.8.1"
license = "GPL-2.0"
citation = "Fu et al. 2012"
doi = "10.1093/bioinformatics/bts565"
pmid = "23060610"
```

支持字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | 上游软件名称。 |
| `type` | string | 来源类型，推荐 `official`、`github`、`gitlab`、`archive`、`docker`、`apt`、`conda`、`other`。 |
| `url` | string | 通用上游主页、仓库或文档 URL。 |
| `homepage` | string | 上游主页。 |
| `repository` | string | 上游仓库，例如 `weizhongli/cdhit`。 |
| `repo` | string | `repository` 的兼容别名；index 输出会归一化为 `repository`。 |
| `release_url` | string | 上游发布页。 |
| `docker_image` | string | 上游已有 Docker 镜像。 |
| `version` | string | 被包装的上游版本。 |
| `license` | string | 上游软件许可证。 |
| `citation` | string | 引用信息。 |
| `doi` | string | DOI。 |
| `pmid` | string | PubMed ID。 |

如果 `[upstream]` 不存在，或没有任何有效字段，index 中会省略 `upstream` 字段。

新的 release 推荐直接把 upstream 元数据写在这里。index 侧
`metadata-overrides.toml` 可以为已经存在 upstream 的历史不可变 record 补充
`license`、`citation`、`doi`、`pmid` 等上游归属/引用字段，但不替代新 package 的
app 侧信息来源。

## Tool 示例

以下示例说明字段组合，不表示对应版本或镜像仍在索引中。

```toml
[package]
name = "blast"
kind = "tool"
version = "2.16.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/blast"

[command]
name = "taf-blast"

[runtime]
pipe = true
command_mode = true

[container]
image = "ghcr.io/taffish/blast:2.16.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"

[smoke]
backend = "docker"
timeout = 60
exist = ["blastn"]
test = ["blastn -help"]

[platform]
os = "linux,darwin"
arch = "amd64,arm64"
container = "required"

[meta]
domain = "bioinformatics"
category = "sequence-alignment"
summary = "BLAST+ wrapper for sequence similarity search."
keywords = ["blast", "alignment", "sequence-search"]

[upstream]
name = "BLAST+"
type = "official"
url = "https://blast.ncbi.nlm.nih.gov/"
homepage = "https://blast.ncbi.nlm.nih.gov/"
version = "2.16.0"
```

## Flow 示例

```toml
[package]
name = "qc-flow"
kind = "flow"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/qc-flow"

[command]
name = "taf-qc-flow"

[runtime]
pipe = false
command_mode = false

[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

## 版本与 tag 规则

`version` 与 `release` 组合成 version id：

```text
<version>-r<release>
```

例如：

```text
2.16.0-r1
```

Git tag 必须加前导 `v`：

```text
v2.16.0-r1
```

镜像 tag 必须等于完整版本 ID，不额外加 `v`：

```text
ghcr.io/taffish/blast:2.16.0-r1
```

如果 `version = "v0.1.0"`、`release = 1`，完整 ID 和镜像 tag 是 `v0.1.0-r1`，Git tag 是 `vv0.1.0-r1`，命令是 `taf-demo-vv0.1.0-r1`。按版本查询时用 `taf info demo vv0.1.0-r1`，参数解析只去掉一个前导 `v`。

接口文件中的 `taffish:app` 对应如下：

| 接口字段 | 项目来源 |
| --- | --- |
| `repository` | `[repository].url` |
| `appName` | `[package].name` |
| `command` | `[command].name` |
| `version` | 完整 ID `<version>-r<release>`，不是 Git tag |

`[package].release` 管理包装版本；`taffish:revision` 管理同一完整版本的接口描述。每个新完整版本的首份正式描述从修订 1 开始。只更正外部目录描述时递增描述修订，不改包装号或已发 tag。详见 [App 接口](app-interfaces.cn.md)。

## 常见错误

常见问题：

- `command.name` 没有以 `taf-` 开头。
- `repository.url` 指向旧组织或错误仓库。
- `release` 写成字符串而不是整数。
- `main` 不是 `.taf` 文件。
- `docs/help.md` 缺失。
- Dockerfile 路径写错。
- 容器镜像 tag 与 `<version>-r<release>` 不一致。
- 容器化 app 没有 `[smoke]`。
- `[smoke]` 仍然包含默认 `TODO` 占位。
- flow 使用了 `[[taf: ...]]`，但 `[dependencies]` 缺失或版本不一致。
- 把 `[upstream]` 当成 app 自己的 GitHub 仓库信息。
