# TAFFISH app 开发者指南

[English](../en/app-developer-guide.en.md) | [中文](app-developer-guide.cn.md)

本文以 TAFFISH 0.13.2 为准，从新建项目讲到发布后验证。先用 `taf --version` 确认本机版本。

本地开发不需要加入官方组织。示例中的 `taffish` 仓库和镜像是占位地址，请替换成你有权维护的地址。进入官方 Hub 需联系维护者审核；向自己的仓库推送 tag 不等于被官方收录。

本文是通用 app 生命周期指南。精确字段含义以 [`taffish.toml` 规范](taffish-toml-spec.cn.md)
为准；Dockerfile、GHCR 和 smoke 细节以 [容器化 app 最佳实践](container-apps.cn.md)
为准；官方 Hub app 的精修 checklist 以 [官方 taf-app 精修手册](taf-app-curation-guide.cn.md)
为准；出错时优先查 [故障排查](troubleshooting.cn.md)。

## 目录

- [开发目标](#开发目标)
- [选择 app 类型](#选择-app-类型)
- [创建项目](#创建项目)
- [项目结构](#项目结构)
- [编写 `taffish.toml`](#编写-taffishtoml)
- [编写 `src/main.taf`](#编写-srcmaintaf)
- [参数设计与 `@:` 块参数](#参数设计与--块参数)
- [编写帮助文档](#编写帮助文档)
- [从接口模板到 ready](#help-v1)
- [容器化 tool app](#容器化-tool-app)
- [flow app 与依赖](#flow-app-与依赖)
- [本地检查与运行](#本地检查与运行)
- [构建](#构建)
- [发布](#发布)
- [发布后检查](#发布后检查)
- [维护版本](#维护版本)
- [发布前检查清单](#发布前检查清单)

## 开发目标

一个合格的 TAFFISH app 应该满足：

- 有清晰的 package name 和 command name。
- 有稳定的版本号和 release 号。
- 有可运行的 `src/main.taf`。
- 有用户可读的 `docs/help.md`，发布时另有有效的英文 `docs/interface.cwl`。
- 如果依赖容器，则镜像 tag 与 TAFFISH version id 对齐。
- 如果依赖容器，则 `[smoke]` 已替换为真实检查，而不是默认 `TODO` 占位。
- 如果准备进入公开 Hub，则尽量填写 `[meta]` 发现元数据。
- 如果包装第三方生信软件，则尽量填写 `[upstream]`。
- 如果是 flow，则准确声明 `[dependencies]`。
- 通过 `taf check`，用 `taf build` 构建并实测版本化命令。
- 申请进入 Hub 时能由索引验证发布仓库和 tag。

## 选择 app 类型

TAFFISH 当前有两类 app。

### Tool app

Tool app 用于包装一个具体工具，例如 BLAST、BWA、CD-HIT、FastQC。它通常：

- 包装一个上游软件。
- 可以绑定容器镜像。
- `runtime.pipe = true`。
- `runtime.command_mode = true`。
- 用户安装后直接获得一个工具命令。
- 当运行时第一个参数不像选项时，可以自动把用户给出的命令放进同一个 app
  运行环境/容器中执行。

### Flow app

Flow app 用于组合多个 TAFFISH app，形成分析流程。它通常：

- 使用 `<taffish>` 标签。
- 使用 `[[taf: ...]]` 调用其他 taf app。
- 在 `[dependencies]` 中声明依赖。
- `runtime.pipe = false`。
- `runtime.command_mode = false`。

简单判断：

- 如果你在包装一个已有命令行软件，选 tool。
- 如果你在串联多个 taf app，选 flow。
- 如果既需要上游工具又需要多步骤流程，通常先把上游工具拆成 tool，再用 flow 组合。

## 创建项目

以下示例任选一个，在项目的父目录运行。`taf new` 不覆盖已有目录。

Flow（省略 `--flow` 也是 Flow）：

```sh
taf new my-flow --flow
```

不带镜像的工具：

```sh
taf new my-tool --tool
```

带 Dockerfile 和镜像构建工作流的工具（`--no-actions` 可省去工作流）：

```sh
taf new my-tool --tool --docker \
  --version 0.1.0 \
  --release 1 \
  --license Apache-2.0 \
  --repo https://github.com/taffish/my-tool
```

`--repo` 只设置项目仓库。即使换了仓库所有者，上例的默认镜像仍为 `ghcr.io/taffish/my-tool:0.1.0-r1`。可在 `--docker` 后加 `--image` 指定自己的镜像地址。

复用已有镜像的工具（不加 `--docker`）：

```sh
taf new my-tool --tool --image ghcr.io/taffish/my-tool:0.1.0-r1
```

这种写法生成镜像引用和 smoke 元数据，不生成 Dockerfile 或镜像构建工作流。两种容器项目都要把主文件中的示例 `echo` 换成实际调用，让主文件的静态镜像引用与 `[container].image` 一致。运行 `taf check` 或 `taf build` 前，确认镜像标签与 `[package]` 中的 `<version>-r<release>` 一致，并把 `[smoke]` 里的 `TODO` 换成实际检查；复用已有镜像也不例外。自行构建镜像时还要改写示例 Dockerfile。`--license` 目前只支持 Apache-2.0 模板。另行核对上游的分发条件。

## 项目结构

标准项目：

```text
my-tool/
  .gitignore
  release.md
  taffish.toml
  src/
    main.taf
  docs/
    help.md
    interface.cwl          # TAFFISH 0.13.0+
  target/
    .gitkeep
  README.md
  LICENSE
```

带 Dockerfile 的项目还包括（默认启用工作流）：

```text
my-tool/
  docker/
    Dockerfile
  .github/
    workflows/
      build-image.yml
```

关键文件职责：

- `taffish.toml`：app 元数据、运行方式、依赖、容器、smoke checks、平台和 upstream 信息。
- `src/main.taf`：app 的 TAFFISH 源码。
- `docs/help.md`：构建后命令的 `--help` 输出来源。
- `docs/interface.cwl`：从 TAFFISH 0.13.0 起，`taf new` 会为工具和 Flow 的对外命令生成 CWL v1.2 模板。填写实际输入、输出、基础用法及示例，符合规范后将 `taffish:status` 设为 `ready`。[App 项目规范](https://github.com/taffish/taffish/blob/main/docs/standards/zh-CN/taffish-project-spec.md)
- `target/`：本地构建产物目录，不应作为源码手工维护。
- `docker/Dockerfile`：容器化 tool app 的镜像定义。
- `.github/workflows/build-image.yml`：镜像构建工作流。
- `release.md`：被 ignore 的本地发布说明草稿，用于 publish message 和 GitHub Release notes。

仓库的 `main` 文档可能与本机版本不同。请在同版 Core 源码中查阅 `docs/standards/zh-CN/taffish-project-spec.md`。`release.md` 只供 `taf publish --release` 使用，不应作为源码提交。

## 编写 `taffish.toml`

最小 tool 示例：

```toml
[package]
name = "my-tool"
kind = "tool"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/my-tool"

[command]
name = "taf-my-tool"

[runtime]
pipe = true
command_mode = true
```

最小 flow 示例：

```toml
[package]
name = "my-flow"
kind = "flow"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/my-flow"

[command]
name = "taf-my-flow"

[runtime]
pipe = false
command_mode = false
```

`[repository].url` 应该填写 TAFFISH app 的 canonical GitHub 仓库地址。官方 Hub
package 不要在这里填写 Gitee 或内部镜像 URL。从 TAFFISH `0.2.0` 开始，镜像通过本地 `taf`
运行时配置处理，`[[source.rewrite]]` 会在 install 时重写 canonical URL。

推荐补充发现元数据：

```toml
[meta]
domain = "bioinformatics"
category = "sequence-clustering"
summary = "CD-HIT wrapper for clustering biological sequences."
keywords = ["cd-hit", "clustering", "sequence-identity"]
```

`[meta]` 对本地开发是可选的，但准备进入公开 Hub 的 app 推荐提供。它可以改善
Hub 搜索、筛选和详情页展示。

推荐补充 upstream：

```toml
[upstream]
name = "CD-HIT"
type = "github"
url = "https://github.com/weizhongli/cdhit"
homepage = "https://github.com/weizhongli/cdhit"
repository = "weizhongli/cdhit"
version = "4.8.1"
license = "GPL-2.0"
citation = "Fu et al. 2012"
doi = "10.1093/bioinformatics/bts565"
pmid = "23060610"
```

`[upstream]` 描述的是被包装软件的原始来源，不是 TAFFISH app 自己的仓库来源。
对生信工具，尽量补充已确认的学术归属信息：推荐填写 `citation` 和 `doi`；
如果 canonical paper 已被 PubMed 收录，也推荐填写 `pmid`。不能确认时宁可留空，
不要猜测。

新的公开 release 应该把发现元数据和 upstream 元数据保存在 `taffish.toml` 中。
如果已经发布且不可变的历史版本只是需要修正展示元数据，或补充已有 upstream 仓库的
归属/引用信息，官方 index 维护者可以使用 `metadata-overrides.toml`，而不是为此发布新的
app release。

更完整的字段规范见 [taffish.toml 规范](taffish-toml-spec.cn.md)。

## 编写 `src/main.taf`

Tool app 通常使用 `<taf-app:...>`：

```taf
<taf-app:shell>
my-tool ::*ARGV*::
```

容器化 tool app：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

以下示例假设已经安装并启用了 `taf-my-tool` 别名。先看薄 wrapper 如何转发选项：

```sh
taf-my-tool -- --help
taf-my-tool -- --input sample.fa --output result.txt
```

这些选项式调用会使用 `src/main.taf` 中的默认主体。但 tool app 还支持自动命令模式：

```sh
taf-my-tool my-tool --help
taf-my-tool helper-command --help
```

在 `<taf-app:...>` 中，去掉 wrapper 选项后，如果第一个实参去掉首尾空格、制表符后非空且不以 `-` 开头，实参会用空格拼成一条命令，替代默认主体。`--` 只结束 wrapper 选项解析。因此要传位置参数请写 `taf-my-tool my-tool sample.fa`，不要写 `taf-my-tool -- sample.fa`。`[runtime]` 的 `pipe`、`command_mode` 是声明，不会切换这一行为。`::*ARGV*::` 展开为 shell 文本，不保证保留任意参数边界。

预览 `taf-my-tool -- --help` 时写 `taf-my-tool --compile --help`。编译预览和 Flow 内联调用不加启动器的分隔符；上游程序自己的 `--` 仍要保留。含空格的路径如何跨过下一层 shell，见[包装器调用](taf-script-tutorial.cn.md#wrapper-calls)。

Flow app 通常使用 `<taffish>`：

```taf
<taffish>
[[taf: taf-fastqc-v0.12.1-r1 fastqc sample.fq]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc .]]
```

参数使用 `::...::`：

```taf
<taf-app:shell>
my-tool --threads ::(--/-t)threads=4:: --input "::!(--/-i)input::"
```

建议：

- 参数名尽量稳定，避免发布后频繁改 CLI。
- tool app 尽量把上游工具原始参数保留下来。
- flow app 尽量使用 exact versioned command，例如 `taf-fastqc-v0.12.1-r1`。
- 不要把大量复杂 shell 逻辑塞进一行，保持可读性。

## 参数设计与 `@:` 块参数

TAFFISH app 的参数设计不只是把 shell 字符串拼起来。对 tool app 来说，参数系统可以把上游工具的 CLI 暴露成稳定的 taf 命令；对 flow app 来说，`@:` 块参数尤其重要，因为它可以把一个分析步骤需要的一组底层参数封装成一个可复用、可扩展的步骤参数。

普通参数适合直接映射到用户输入：

```taf
ARGS
<!(--/-i)input>
<(--/-o)output>
  result.tsv
<(--/-t)threads>
  4

RUN
<taf-app:shell>
my-tool --input "::input::" --output "::output::" --threads "::threads::"
```

这里的双引号保留普通空格，不能阻止所有 shell 展开。下面的 Flow 示例只使用不含空格和 shell 特殊字符的简单路径。实传参数块会逐项编码，使用时不要给整块加引号。如果子步骤再用命令模式拼接文本，仍要核对最终接收端的参数个数、顺序和原值。

`@:` 块参数适合作为“某一步的高级追加参数槽”：

```taf
ARGS
<!(--/-i)input>
<(--/-o)outdir>
  qc
<(--/-t)threads>
  4

<(@:)fastqc-step>

<(@:)multiqc-step>

RUN
<taffish>
mkdir -p ::outdir:: || exit 1
[[taf: taf-fastqc-v0.12.1-r1 fastqc --threads ::threads:: --outdir ::outdir:: ::input:: ::(@:)fastqc-step::]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc --outdir ::outdir::/multiqc ::outdir:: ::(@:)multiqc-step::]]
```

这个例子里：

- `input` 和 `outdir` 是 flow 的领域参数。
- `threads` 是 flow 顶层常用参数。
- `fastqc-step` 和 `multiqc-step` 默认都是空槽。
- 用户只有显式传入 `@fastqc-step: ... @:` 或 `@multiqc-step: ... @:` 时，才会追加底层工具原生参数。

这种写法的好处是：flow 的主逻辑保持清晰，普通用户调整的是稳定领域参数，高级用户仍能在必要时按步骤追加底层工具原生参数。

在 `ARGS` 的正文中，普通参数引用优先使用 `::name::`。`@name` 和 `@{name}` 也可以引用参数，但更适合用在默认值表达式或拼接场景，例如 `::(--/-p)prefix=out-@{input}::`。

建议：

- 对外暴露稳定、领域化的参数名，例如 `input`、`outdir`、`genome`、`threads`。
- 用 `(@:)step-name` 为一个工具调用步骤提供默认空的高级追加参数槽。
- 在正式 flow 中，每个会影响分析结果、资源占用或主要报告内容的真实 `[[taf: ...]]`
  call site 都应有对应的 `::(@:)step-name::` 高级参数入口。
- 同一个 taf app 多次调用时，按 call site 拆分 block 名称，例如 `salmon-index-step`
  和 `salmon-quant-step`，不要用一个宽泛的 app 级 block 同时控制多个步骤。
- `::(@:)step-name::` 默认展开为空；不要在源码、模板、shell 变量或 helper script 中预填默认参数。
- flow 自己需要的默认工具参数直接写在命令本体中，并作为正常行为文档化。
- 不传任何 `@step:` 参数时，flow 默认路径仍应完整可用；`@:` 是高级扩展入口，不是普通用户的必填参数。
- 用户实际传入的 step 参数应记录到 `commands.sh`、`run.manifest.json` 或等价 provenance。
- 发布后尽量不要修改已有参数名，必要时新增参数并保持旧参数兼容。

## 编写帮助文档

`docs/help.md` 是必需文件。在项目根目录执行 `taf build` 后，以下命令显示快照中的帮助，无需另行安装：

```sh
target/taf-my-tool-v0.1.0-r1 --help
```

建议包含：

- app 简介
- 上游软件来源
- 常用命令示例
- 参数说明，包括 `@:` 块参数中暴露出的领域参数和 `extra` 参数
- 输入输出说明
- 容器镜像说明
- 版本信息
- 引用方式
- 许可证说明

帮助会直接显示在终端。官方项目用纯文本，不加 Markdown 标题和代码围栏。例如：

```text
my-tool — A TAFFISH wrapper for My Tool.

Usage:
  taf-my-tool-v0.1.0-r1 --input sample.fa --output result.txt
```

<a id="help-v1"></a>
## 从接口模板到 ready

`taf new` 给工具和 Flow 都生成 `docs/interface.cwl`，描述用户调用的封装命令。它不是用来执行流程的 CWL 工作流，也不替代 `--help`。

**先练习离线校验。** 从同版 Core **源码根目录**运行以下示例。它只覆盖临时目录中新建的模板，使用身份完全匹配的测试文件：

```sh
(
  set -e
  repo=$PWD
  work=$(mktemp -d)
  cd "$work"
  taf new contract-demo --tool --version 0.1.0
  cd contract-demo
  taf check
  cp "$repo/test/taf-project/interface-v1.cwl" docs/interface.cwl
  taf check
)
```

第一次应提示模板仍待填写；第二次应通过 `ready` 描述校验。测试文件描述的是虚构计数器，脚手架没有实现它。不要发布这个练习项目。多入口与 Flow 示例见同版源码的 `docs/standards/examples/greetings.cwl` 和 `counter-flow.cwl`。

**填写自己的项目：**

1. 保持单个自足的 UTF-8 JSON 文件，采用 CWL v1.2 和 `taffish:profile = help-v1`，`taffish:baseLanguage` 为 `en`，标题、正文和示例都用英文。`taffish:app` 的 `repository`、`appName`、`command`、`version` 必须逐项匹配项目，版本要含 `-rN`。
2. 清点外部操作，用 `taffish:entryBasis` 和 `taffish:evidence` 记录依据。`baseCommand` 从 wrapper 命令开始。分别记录入口分派、输入、输出、绑定、默认值、约束、结果、标准流和副作用。Flow 描述自己的入口和转发参数槽，不照抄子工具参数表。
3. 每个输入的 `doc` 按顺序写 `Purpose:`、`Value:`、`If omitted:`、`Conditions:`、`Example:`。每个入口至少给一个 `basic` 场景，每个 `basic` 场景至少给一个满足类型、硬规则和标准输入前提的 `complete` 示例。核对省略参数、显式覆盖和实际输出。
4. 默认 `taffish:status` 为 `template`，`taffish:entryCoverage` 为 `unknown`。如实标出 `partial` 及具体缺口；部分覆盖不妨碍 `ready`，但不能省掉必填说明。内容就绪后改为 `ready`，再执行 `taf check`，并实际运行所写示例。

校验只检查静态描述。精确字段和完整示例见同版源码的 `docs/standards/zh-CN/help-v1-examples.md`；安装后如何查询和更新见 [App 接口](app-interfaces.cn.md)。

## 容器化 tool app

如果 tool app 依赖复杂系统包、编译环境或生信软件，推荐使用容器。

以下配置适用于自行构建镜像的项目。复用已有镜像时省去 `dockerfile` 和 `build_platforms` 两行，保留 `image` 和 `[smoke]`：

```toml
[container]
image = "ghcr.io/taffish/my-tool:0.1.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"

[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

最小入口：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

要求：

- 镜像 tag 应与 `<version>-r<release>` 一致。
- 自行构建镜像时，Dockerfile 和使用的镜像构建工作流应随 app 仓库版本化。
- GHCR package 应设置为 public，否则用户无法拉取。
- `[smoke]` 应包含真实检查，用于证明目标可执行文件存在，并且一个最小命令可以运行。

`taf check` 会校验 `[smoke]` 结构，并拒绝默认 `TODO` 占位。它不会在本地运行
smoke 命令。公开 Hub/index 自动化在镜像可用后运行 smoke；required 失败阻止新版本收录，advisory 后端失败仍显示在报告中。

本节只给出最小形状。Dockerfile 设计、运行时挂载、GHCR 可见性、本地 Docker/Podman
测试和 smoke 细节见 [容器化 app 最佳实践](container-apps.cn.md)。如果是在精修官方
Hub app，还应参考 [官方 taf-app 精修手册](taf-app-curation-guide.cn.md)。

## flow app 与依赖

Flow app 通过 `[[taf: ...]]` 调用其他 app：

```taf
<taffish>
[[taf: taf-trim-v1.0.0-r1 trim sample.fq]] || exit 1
[[taf: taf-align-v2.0.0-r1 align sample.trimmed.fq]]
```

依赖应写入 `taffish.toml`：

```toml
[dependencies]
taf-trim = "1.0.0-r1"
taf-align = "2.0.0-r1"
```

如果同一个 flow 需要同一 app 的多个版本：

```toml
[dependencies]
taf-align = ["2.0.0-r1", "2.1.0-r1"]
```

这表示两个版本都需要安装，不表示二选一。

更多细节见 [Flow 与依赖指南](flow-dependencies.cn.md)。

## 本地检查与运行

检查项目：

```sh
taf check
```

编译当前项目：

```sh
taf compile -- --input sample.fa
```

准备好 `sample.fa` 和运行环境后，运行当前项目。若需先构建镜像，改用下一组命令：

```sh
taf run -- --input sample.fa
```

仅当 `[container]` 声明了 `image` 和指向已有文件的 `dockerfile` 时，才可以先在本地构建镜像，再用相同后端试运行：

```sh
taf build --image --backend docker
taf run --backend docker -- --input sample.fa
```

从 0.13.2 起，`taf run --backend docker` 会把本次选择沿自动编译的 `[[taf: ...]]` 逐层传下去，即使父 Flow 没有容器。含 `container` 的标签（包括 `<podman/container:...>`）使用 Docker，不可用时编译失败。只列具体后端的标签按声明顺序选择可用后端，例如 `<taf-app:podman:...>` 仍用 Podman，但更深一层的 `<container:...>` 仍收到 Docker 请求。

手写 shell 调用不参与这条传递链。未指定后端时，每次编译都读取当时的环境。`taf run -- --backend docker` 把 `--backend docker` 当作 App 参数；`taf compile` 或 MCP 预览不会预先固定后续子编译的后端。

命令 wrapper 安装后，或者直接使用 `taffish` 编译时，可以用
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` 在运行时强制泛化容器标签：

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile --help
```

这个环境变量不会覆盖显式 backend 标签。本地项目运行时，`taf run --backend ...`
的优先级高于这个环境变量。

验证管道时，分别捕获 stdout 和 stderr。0.13.2 的 `taf run` 原样传递管道输入和两路输出；终端输入仍返回 EOF。生成的脚本把自动拉取进度送到 stderr，[拉取失败](troubleshooting.cn.md#ghcr-镜像拉取失败)时不再启动容器。

本地镜像只在某个后端可用时，优先用上述临时选择。仅当 app 本身依赖某个后端时，才在 `src/main.taf` 固定后端：

```taf
<taf-app:podman:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

如果 app 本身可移植，但不同后端需要不同 runtime 参数，应保留泛化 `container` 标签，并使用
TAFFISH `0.9.0` 的结构化 runtime 参数：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-tool ::*ARGV*::
```

这用于 app 实现需求。例如被封装工具正常运行就需要 GPU 时，GPU 参数应该写在 app
源码中。`TAFFISH_DOCKER_RUN_ARGS`、`TAFFISH_PODMAN_RUN_ARGS` 或
`TAFFISH_APPTAINER_RUN_ARGS` 只用于本机、站点、平台或单次运行策略，不用于表达 app
自身语义。

常见检查内容：

- `taffish.toml` 必需字段。
- `[package].main` 指定的主文件（默认 `src/main.taf`）是否存在并可解析。
- `docs/help.md` 是否存在。
- 使用 TAFFISH 0.13.0 及以上版本时，`taf check` 会离线检查已有的 `docs/interface.cwl`。缺少该文件的旧项目仍可通过，格式有效的模板也可通过并提示待填写。
- 若声明了 `[container].dockerfile`，对应的文件是否存在。
- 容器镜像 tag 是否匹配当前 version/release。
- flow 依赖是否声明。

## 构建

只构建版本化启动器和快照，不构建镜像。非容器项目和只用 `taf new ... --image` 复用已有镜像的项目都用这条命令：

```sh
taf build
```

若项目同时声明了 `[container].image` 和 `[container].dockerfile`，也可以一次构建镜像和启动器：

```sh
taf build --all --backend docker
```

`taf build --image` 只构建镜像，不更新启动器。未声明 `[container].dockerfile` 时，它和 `taf build --all` 都会报错。两种命令都可以用 `--backend docker` 或 `--backend podman` 选择构建后端。

构建产物：

```text
target/taf-my-tool-v0.1.0-r1
target/.taf-my-tool-v0.1.0-r1/
```

0.13.2 用 UTF-8 写入 `taf run` 的临时脚本和 `taf build` 生成的启动器。命令读取冻结快照。修改源码或文档后重新 `taf build`；匹配的产物会复用。构建 Flow 时，若[依赖命令和版本](taffish-toml-spec.cn.md#dependencies)一致，0.13.2 保留 `taffish.toml` 原文；有变化时检查重写后的依赖节。用旧版 Linux/LispWorks 重建前先备份含非 ASCII 文本的清单；如有截断，先[恢复可靠副本](troubleshooting.cn.md#flow-manifest)。

升级时一起更新三个核心命令。标准启动器通过 `TAFFISH` 或 `PATH` 选中新编译器即可继续使用；[以前导出的 shell 脚本](troubleshooting.cn.md#old-output)要重新生成。以已补齐接口的薄工具为例，分别核对快照、版本、包装帮助、编译文本和上游帮助：

```sh
cmp docs/interface.cwl target/.taf-my-tool-v0.1.0-r1/docs/interface.cwl
target/taf-my-tool-v0.1.0-r1 --version
target/taf-my-tool-v0.1.0-r1 --help
target/taf-my-tool-v0.1.0-r1 --compile --help
target/taf-my-tool-v0.1.0-r1 -- --help
```

## 发布

在 app 项目根目录运行 `taf check`，通过后再发布。确认 `docs/help.md` 存在，
`[repository].url` 指向这次要发布的仓库。容器化 app 还需确认已有镜像可用或自建镜像能成功构建，
并在 `[smoke]` 中写好实际检查，不能保留脚手架占位值。如果同名 tag 指向不同的提交，
或已有 Release 与本次发布意图冲突，请停止发布。

使用 TAFFISH 0.13.0 及以上版本时，每次 `taf publish` 都要求待发布提交中含有有效、状态为 `ready` 的 `docs/interface.cwl`，仅发布 tag 时也一样。核对描述中的包名、命令、仓库和含封装修订号的完整版本（例如 `1.2.3-r2`）均与 `taffish.toml` 一致。允许明确声明部分覆盖。

发布目标是 GitHub 仓库。检查根目录的 `LICENSE` 有实际许可正文，并审核拟提交文件。如果项目在 Git 工作树内，以下第一条命令必须指向包含 `taffish.toml` 的 App 根目录；若只找到父仓库请停止，先为 App 准备独立仓库。项目不在任何工作树时，正式发布可以初始化仓库。

```sh
git rev-parse --show-toplevel
git status --short --untracked-files=all
git ls-files -- target/ release.md
```

预期 `target/` 只跟踪 `.gitkeep`，`release.md` 不跟踪。`.gitignore` 不会撤销已经跟踪的文件。预演会核查拟发布内容；执行或恢复发布时还要核对实际提交。只发 tag 也先预演：

```sh
taf publish --dry-run
```

**选择发布渠道。** 版本号无需高于所有历史 tag。只有交付预览版时才选预发布：

| 你想发布什么？ | 选项 | GitHub 上的结果 |
| --- | --- | --- |
| 新的推荐正式版 | `--release`（或 `--release --latest`） | 新 Release 标为 Latest。 |
| 供试用的预览版 | `--release --pre` | 创建预发布版，不设为 Latest。 |
| 不替代推荐版本的维护版 | `--release --no-latest` | 创建正式 Release，不设为 Latest。 |
| 只发布 tag，不创建 GitHub Release | 不加 `--release` 和渠道选项 | 推送 tag，不改变 Latest。 |

`--latest`、`--pre`、`--no-latest` 最多选一个。使用旧版时，可用 `taf --version`
和 `taf publish --help` 核对支持的选项。选择 `--release` 时，先写好不纳入 Git 的
`release.md`：第一行用作发布提交的摘要，全文用作 GitHub Release 说明。从 0.8.1 起，
首行不能是默认占位符 `TODO` 或 `TODO: release summary`；正常摘要中可以出现 `todo`。

**用选好的参数预览。** 默认发布 App 源码。要发布新的推荐正式版，先运行：

```sh
taf publish --release --dry-run
```

预演可能查询远端；核对仓库、远端检查状态、tag、渠道、提交内容和构建选项。预演不构建、不提交、不打 tag、不推送，也不创建 GitHub Release。

若要在创建发布提交前顺便构建本地命令包装器和快照，预演和正式发布时都加 `--build`。该选项不构建容器镜像。
预发布加 `--pre`；经授权创建不存在的公开仓库时，预演就加 `--create-repo --public`。实际创建仓库时默认还会配置不可变 Release 和发布标签规则集，请先确认有相应管理权限。

**确认后再发布。** 保留全部已核对的选项，只将 `--dry-run` 换成 `--yes`。
上面推荐正式版的例子对应：

```sh
taf publish --release --yes
```

**发布失败后，先查[发布事务记录](troubleshooting.cn.md#publish-retry)。** 预演不写事务，也不锁定标签。

- 0.13.2 新发起的 `--yes` 若未通过首次仓库预检，不会新建事务。核实地址和权限后可以修正选项，重新预演。
- 已有事务（包括 0.13.1 留下的记录）即使 `commit` 为空也要保留原仓库、选项和 `release.md`。去掉 `--yes` 预演，确认后按原命令续发。
- 共用同一 TAFFISH 用户目录时，同一仓库、同一标签的第二条并发 `--yes` 会在读取事务前报 `[publish:conflict]`。等第一条结束并核实结果，不要删锁文件。

续发会跳过已匹配的步骤；提交、tag 或 Release 冲突时停止。已完成的版本不会被重新发布，也不会从后续版本取回 Latest。tag 已发布，不代表镜像构建成功或 Hub Index 已收录。

## 发布后检查

先检查本地仓库：

```sh
git tag
git status
git remote -v
```

再检查远端：

- GitHub release tag 是否存在。
- 如果使用镜像构建工作流，GitHub Actions 是否构建成功。
- 如果使用 GHCR，package 是否公开。
- 如果新的容器化版本没有进入 index，检查 `taffish-index` report；可能是 smoke 或 digest gate 未通过。
- `taffish-index` 下一次自动运行后是否收录 app。
- [TAFFISH Hub](https://taffish.github.io/zh/) 是否能看到该版本。
- 本地执行 `taf update` 后是否能 `taf install`。

手动验证：

```sh
taf update
taf search my-tool
taf info my-tool 0.1.0-r1
taf install --dry-run my-tool 0.1.0-r1
```

写全版本号，避免查到默认版。核对来源提交、镜像及接口记录，安装预演不代表实际安装成功。公开前私有测试可改用本地项目：

```sh
taf install --from /path/to/my-tool
taf list
taf which taf-my-tool-v0.1.0-r1
```

`taf install --from` 会检查本地项目、把当前工作树复制到选定的 TAFFISH home、
构建带版本的 command wrapper，并把来源记录为 `[local-project] <PROJECT-ROOT>`。
它不需要先运行 `taf update`，不会自动安装依赖，也不证明索引里有可用的接口记录。

## 维护版本

TAFFISH 使用：

```text
version = "0.1.0"
release = 1
version_id = "0.1.0-r1"
tag = "v0.1.0-r1"
```

什么时候增加 `release`：

- TAFFISH 包装逻辑修复。
- Dockerfile 修复。
- 帮助文档修复。
- app 元数据修复。
- 上游软件版本不变，但 TAFFISH 打包方式变化。

什么时候增加 `version`：

- 上游软件版本变化。
- flow 的主要功能版本变化。
- app 行为发生需要用户明确感知的变化。

不要覆盖已发布的 tag。若更改包内文件，发布新的包装版本，例如从 `0.1.0-r1` 到 `0.1.0-r2`，同步更新接口身份，新版本首份正式描述的 `taffish:revision` 从 1 开始。若只修正外部目录中的接口描述，保持相同完整版本，递增描述修订号，不改已发包或 tag。

## 发布前检查清单

发布前逐项确认：

- [ ] `taffish.toml` 中 `name`、`version`、`release`、`repository.url` 正确。
- [ ] `command.name` 以 `taf-` 开头。
- [ ] `src/main.taf` 可以被 `taf check` 解析。
- [ ] `docs/help.md` 已更新。
- [ ] 使用 TAFFISH 0.13.0 及以上版本时，待发布提交已包含有效、状态为 `ready` 的 `docs/interface.cwl`，其身份和完整包装版本与本 App 相符。
- [ ] 如果准备进入公开 Hub，`[meta]` 中包含有用的 domain、category、summary 和 keywords。
- [ ] 如果是 tool app，确认上游软件来源写入 `[upstream]`。
- [ ] 对学术生信工具，`[upstream]` 包含已确认的 `license`、`citation`、`doi`，以及可选的 `pmid`。
- [ ] 如果是容器化 app，镜像 tag 与 `<version>-r<release>` 一致。
- [ ] 如果是容器化 app，`[smoke]` 已经包含真实的 `exist` 或 `test` 检查，并且没有 `TODO` 占位。
- [ ] 复用已有镜像时，运行后端可以使用该镜像。自行构建时，镜像构建和 `taf run --backend ...` 使用同一后端。
- [ ] 如果要在公开发布前测试私有 app，`taf install --from <PROJECT-DIR>` 可以从项目根目录或子目录正常安装。
- [ ] 如果是 flow app，`[dependencies]` 与 `[[taf: ...]]` 一致。
- [ ] `taf run` 在本地通过。
- [ ] `taf build` 通过，或已声明镜像及 Dockerfile 并通过 `taf build --all`。
- [ ] 要创建 GitHub Release 时，`release.md` 已写好首行摘要和发布说明。
- [ ] 已用 `--dry-run` 预览 `taf publish` 计划，核对了拟采用的渠道和构建选项。
- [ ] 发布后检查 GitHub Actions 和 Hub index。
