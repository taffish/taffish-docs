# 官方 taf-app 精修手册

[English](../en/taf-app-curation-guide.en.md) | [中文](taf-app-curation-guide.cn.md)

本手册供 TAFFISH Hub 维护者检查一个 App 能否发布和收录。新项目从 TAFFISH 0.13.2 的 `taf new` 开始。生成的模板还需补齐元数据、帮助和测试。`augustus` 是早期案例，请以本版模板为准。

查字段用 [`taffish.toml` 规范](taffish-toml-spec.cn.md)，查镜像实现用[容器化 App 最佳实践](container-apps.cn.md)。旧版请参阅 [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/taf-app-curation-guide.cn.md)、[0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/taf-app-curation-guide.cn.md)。

## 目录

- [定位](#定位)
- [推荐工作流](#推荐工作流)
- [以 `taf new` 为边界](#以-taf-new-为边界)
- [`taffish.toml`](#taffishtoml)
- [`src/main.taf`](#srcmaintaf)
- [`docker/Dockerfile`](#dockerdockerfile)
- [`docs/help.md`](#docshelpmd)
- [`docs/interface.cwl`](#docsinterfacecwl)
- [`README.md`](#readmemd)
- [`release.md`](#releasemd)
- [Smoke 设计](#smoke-设计)
- [版本与 release 策略](#版本与-release-策略)
- [发布前检查](#发布前检查)
- [发布后检查](#发布后检查)
- [不要做的事](#不要做的事)
- [Augustus 模板要点](#augustus-模板要点)

## 定位

官方 taf-app 的目标是：

- 把上游工具放进可移植、可索引、可验证的 TAFFISH 包装中。
- 让用户通过稳定的 `taf-xxx` 命令运行上游工具。
- 让 Hub index 能记录源码 commit、容器 digest、platform 和 smoke/trust 状态。
- 让 AI 客户端和维护者能读懂 app 的用途、入口、容器和检查方式。

官方 taf-app 不应该试图重新设计上游工具的 CLI。通常最好的 wrapper 是薄的：
提供一致入口、容器运行环境、帮助文档、版本元数据和 smoke gate，把具体功能仍交给
上游工具。

## 推荐工作流

推荐从 `taf new` 开始：

```sh
taf new my-tool --tool --docker \
  --version 1.0.0 \
  --release 1 \
  --repo https://github.com/taffish/my-tool
```

上例用于自建镜像的工具。无镜像工具用 `taf new my-tool --tool`；Flow 用 `taf new my-flow --flow`。选用一个脚手架，仓库和镜像地址换成实际授权的地址。Flow 核对完整版本依赖、对外参数和结果，不套用工具专属镜像步骤。

然后按顺序精修：

1. 阅读上游文档，确认主命令、辅助命令、版本策略、安装方式、许可证，以及可用时的
   canonical citation。
2. 设计 Dockerfile，让容器包含真实工作流需要的命令，而不只是主程序。
3. 设计 `src/main.taf`，优先保持薄 wrapper。
4. 精修 `taffish.toml`，尤其是 image、upstream 和 smoke。
5. 写终端帮助 `docs/help.md`，另将 `docs/interface.cwl` 填成与同版实测一致的英文接口说明。
6. 写 `README.md`，让 GitHub 页面说明安装、使用、容器和维护检查。
7. 写 `release.md`，让 `taf publish --release` 生成准确的发布说明。
8. 本地检查、容器 smoke、publish dry-run。
9. 发布后等待镜像构建，再检查 index reports。

## 以 `taf new` 为边界

`taf new` 生成的文件不是普通草稿，而是当前工具链的结构契约。维护 app 时应尊重这个
边界。

通常需要维护的文件：

```text
taffish.toml
src/main.taf
docker/Dockerfile
README.md
docs/help.md
docs/interface.cwl
release.md
```

通常不要手工改的文件：

```text
.github/workflows/build-image.yml
.gitignore
target/
LICENSE
```

例外：

- 旧 app 创建新的不可变 version/release 后继、且现有 Action 可确认只是旧版标准模板时，
  可以在同一次 app 更新中同步 `.github/workflows/build-image.yml`。先在隔离临时目录用当前
  `taf new` 生成 fresh canonical workflow；`cellpose` 只有在与 fresh 模板通过字节级 `cmp`
  时才可作为同源参考。
- Action 同步只能整文件、逐字节原样复制。记录 old、canonical、final SHA256，并用 `cmp`
  证明 final 与 canonical 完全一致；禁止手写、摘取、拼接、格式化或 app-specific 二次修改。
  证据完整时可随本次 app 直接 `taf publish`，不要求独立 Action 提交。参考源不一致、现有
  定制/未提交改动或 workflow 缺失/损坏时停止并报告，不自动覆盖。
- 如果许可证确实变化，更新 `LICENSE` 和 `taffish.toml`。
- 用 `taf build` 重新生成构建产物。保留可复核的验证记录；正式交回时，`target/` 只留普通文件 `.gitkeep`。

## `taffish.toml`

`taffish.toml` 是 app 元数据核心。维护原则是克制：只使用 `taf`、Hub 和 index
明确支持的字段，不为了“看起来更完整”添加工具链读不懂的自定义字段。

推荐结构（虚构工具，发布前必须替换示例元数据；未核实的引用字段不要填）：

```toml
[package]
name = "my-tool"
kind = "tool"
version = "1.0.0"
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

[container]
image = "ghcr.io/taffish/my-tool:1.0.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"

[meta]
domain = "bioinformatics"
category = "sequence-analysis"
summary = "Report sequence length and GC content for each FASTA record."
keywords = ["my-tool", "fasta", "sequence-length", "gc-content"]

[upstream]
name = "My Tool"
type = "github"
url = "https://github.com/owner/project"
repository = "owner/project"
version = "1.0.0"
license = "Apache-2.0"
citation = "Author et al. YEAR"
doi = "10.xxxx/example"
pmid = "12345678"

[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

维护要点：

- `version` 是上游工具版本。
- `release` 是 TAFFISH 包装层 release。
- `[container].image` tag 应与 `<version>-r<release>` 对齐。
- `[repository].url` 是 TAFFISH app 仓库，不是上游仓库。
- 公开 App 建议在 `[meta]` 填写[检索信息](taffish-toml-spec.cn.md#meta)。用一句话说明输入和用途，关键词包含用户会搜索的任务或格式。Hub 网页使用这些字段；从 0.13.1 起，本地 `taf search` 也会检索推荐版本的这些字段。
- `[upstream]` 描述被包装的软件，不描述 TAFFISH app 自己。
- 对生信工具，精修阶段应查阅上游文档、论文页面、DOI 或 PubMed，确认 canonical
  citation。推荐填写 `citation` 和 `doi`；如果能确认 PMID，也填写 `pmid`。不要猜测引用元数据。
- 新 release 应该把 `[meta]` 和 `[upstream]` 写在这里；index 侧
  `metadata-overrides.toml` 只用于已经发布且不可变的历史 record 的展示元数据或
  上游归属/引用字段。
- `pipe` 和 `command_mode` 应反映实际入口能力；它们是声明，不控制编译器分派。
- 不要添加当前工具链不理解的字段。

## `src/main.taf`

大多数容器化 tool app 推荐薄 wrapper：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:1.0.0-r1>
my-tool ::*ARGV*::
```

这种形式为选项式调用提供默认入口：

```sh
taf-my-tool -- --help
taf-my-tool -- --input data.txt
```

`--` 结束 wrapper 选项解析，但不解除自动命令模式。`<taf-app:...>` 的首个运行参数去掉首尾空格、制表符后非空且不以 `-` 开头时，全部实参以空格拼成命令替换主体。传位置参数或子命令时显式写出上游程序名；测试含空格和特殊字符的输入，不要假设 shell 文本保留原始参数边界。

将直接运行的示例改写成[编译预览或 Flow 内联调用](taf-script-tutorial.cn.md#wrapper-calls)时，去掉启动器的 `--`，保留上游程序自己的 `--`。用一个含空格的可信路径，核对实际接收端的参数个数、顺序和原值。

```sh
taf-my-tool my-tool --help
taf-my-tool helper-command --help
```

维护要点：

- 优先使用 `<taf-app:container:...>`，让运行时按环境选择 Docker、Podman 或 Apptainer。
- 只有在必须固定 backend 时，才使用 `<taf-app:docker:...>` 或 `<taf-app:podman:...>`。
- 不要忘记自动命令模式：一个 tool app 可以暴露同一镜像里的辅助可执行程序，不需要
  为每个辅助程序单独声明一个 TAFFISH app。
- 不要在 `.taf` 里复制大量上游逻辑，除非确实需要统一参数或组合步骤。
- 如果第一屏默认运行会很昂贵，考虑让 `docs/help.md` 引导用户使用 `-- --help`。

## `docker/Dockerfile`

Dockerfile 的目标是让上游工具环境自洽，而不是让 smoke 勉强通过。

建议：

- 使用明确 base image tag。
- 优先使用上游官方 release、官方二进制或发行版包。
- 容器里包含真实工作流常用辅助命令。
- 构建期运行最小检查，例如主命令 help、版本、辅助命令 help、Python import。
- 使用 `--no-install-recommends`，清理 apt lists 和构建缓存。
- 如果上游需要编译，优先使用多阶段构建。
- 不要为了缩小镜像删除用户可能需要的官方数据、配置或文档。

可接受的权衡：

- 生信镜像偏大是常见情况。只要来源清楚、功能完整、构建稳定，镜像大不一定是问题。
- 如果上游官方推荐 conda，但 Docker 本身已经提供隔离环境，可以优先考虑直接安装到镜像
  系统环境或 Python 环境中。只有在依赖确实难以复现时再引入 conda。

## `docs/help.md`

`docs/help.md` 是用户运行 `taf-xxx --help` 看到的内容。它应该像终端命令手册，而不是
项目介绍。用户只看 help 就应该能了解基本运行路径、常用选项、输入需求、关键输出和
简单/固定案例。更长的背景、领域意义、完整数据格式说明和维护说明应放在 README 或
中心文档中。
采用英文纯文本。给可复现的小例子，写清输入、选项、输出、覆盖风险、所需资源和挂载位置，说明各后端可用性及替代办法。

示意结构：

```text
taf-my-tool 1.0.0-r1

One-line description.

Usage:
  taf-my-tool [TAF-APP-OPTION]
  taf-my-tool [UPSTREAM-OPTIONS...]
  taf-my-tool -- [UPSTREAM-OPTIONS...]
  taf-my-tool my-tool [UPSTREAM-ARGS...]
  taf-my-tool <COMMAND> [COMMAND-ARGS...]

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               End wrapper options; command mode still applies

Upstream help:
  taf-my-tool -- --help

Default examples:
  ...

Explicit container command examples:
  ...

Container commands:
  ...

Notes:
  ...

Container:
  image: ghcr.io/taffish/my-tool:1.0.0-r1
  supported backends: apptainer, podman, docker

Upstream:
  project:
  source:
  docs:
```

维护要点：

- Help 应该短、准、能直接复制命令。
- 有需要时可以放 README、GitHub 仓库或详细手册的纯文本 URL；不要使用 Markdown
  链接语法，因为 help 会直接输出到终端。
- 解释 `--` 的作用，因为 `--help`、`--version` 可能被 TAFFISH wrapper 自己处理。
- 明确 command mode：`taf-my-tool COMMAND ...` 会在同一容器中运行 `COMMAND`。
- 列出容器内重要辅助命令。
- 不要把大量上游手册全文复制进来，链接到上游文档即可。

## `docs/interface.cwl`

工具和 Flow 的英文 `help-v1` 描述与终端帮助分别维护。按 [App 开发者指南](app-developer-guide.cn.md) 的模板练习起步，再用自己的项目逐项验收：

- 核对 `taffish:app` 下的仓库、包名、命令、完整版本（这里是 `1.0.0-r1`）。首份正式描述的 `taffish:revision` 为 1。
- 对照同版原始帮助、实际参数和结果，复核入口清单、默认行为、转发、典型组合、标准流、输出和副作用。Flow 需要核对自己的对外接口。每个入口至少有一个 `basic` 场景，每个 `basic` 场景至少有一个 `complete` 示例。
- `taf check` 离线检查现有描述。旧项目缺文件和有效的 `template` 可通过；错版、格式不符不能通过。发布预演及实际发布（含只发 tag）都要求有效的 `ready` 描述。明确声明的 `partial` 可以发布，仍要列出依据和缺口。静态通过不能代替示例实测和独立验收。

## `README.md`

README 面向 GitHub 页面、人工审核和深度用户，比 `docs/help.md` 更适合说明包结构。
它应承载背景信息、领域作用、依赖和版本选择、上下游流程、详细输入格式、输出语义、
资源建议、故障定位、citation/license 和维护检查。不要把基本运行所需的信息只放在
README；help 仍应能支撑普通命令行使用。

官方 App 的 README 要包含下例中的引用提示和完整引文，第三方与自研的工具和 Flow 均适用。研究者可自行决定是否引用。

- 在标题和简介后、元数据或首节之前，单列一行引用提示。
- 保留已有许可说明和上游引用，放在 TAFFISH 引文之前。在末节 `## License and Citation` 最后加上 `### Citing TAFFISH` 和下例中的引文。若没有该末节，则以独立的 `## Citing TAFFISH` 收尾。不要把 TAFFISH 论文填入 `[upstream]` 字段。

以容器化工具为例：

```text
# taf-my-tool

Short description.

> If you use TAFFISH in your research, please [cite the TAFFISH paper](https://doi.org/10.1093/bioinformatics/btag825).

## Installation
taf update
taf install my-tool
taf install my-tool 1.0.0-r1
taf install --from .

## Usage
show help
run upstream command
run explicit container commands

## Package
name / command / version / kind / image

## Container
installed commands
installed libraries
build-time checks

## Upstream
project / source / documentation / release page

## Maintainer Notes
taf check
taf compile -- --help
taf publish --release --dry-run
docker build --check -f docker/Dockerfile .

## License and Citation

Package and upstream licenses; upstream citation where applicable.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
```

当前建议：

- 官方 app README 先统一英文。
- 中文说明优先放在中心 docs 或官网，不在每个 app README 里混合双语。
- README 不应承诺 Dockerfile 尚未实现的功能。

## `release.md`

`release.md` 是本地发布草稿，由 `taf publish --release` 使用，通常被 `.gitignore`
忽略，不提交到 app 仓库。

规则：

- 第一行成为 publish message 的一部分。
- 整个文件成为 GitHub Release notes。
- 第一行不能是默认 `TODO` 占位。
- 第一行应该表达本次 release 的真实变化。

首发示例：

```md
# Publish My Tool 1.0.0 as a TAFFISH app

This release packages My Tool 1.0.0 as `taf-my-tool`.
```

包装层修复示例：

```md
# Fix My Tool 1.0.0 smoke metadata

This release updates TAFFISH smoke metadata without changing the upstream
My Tool version.
```

重要原则：

- App release 记录 app 自身变化。
- 如果失败来自 index bug，不要为了绕过 index bug 升 app release。
- 已发布 tag 不应覆盖；如果 app 本身确实需要修复，增加 `release`。

## Smoke 设计

Smoke 是官方 index gate 的核心。它不是完整测试套件，而是低成本证明：

- 容器镜像可拉取和检查 digest/platform。
- 关键命令在 `PATH` 中。
- 主命令能启动并显示 help 或 version。
- 关键运行时依赖可 import 或可执行。
- smoke 容器在无网络环境下仍能完成检查。

推荐写法：

```toml
[smoke]
backend = "docker"
timeout = 120
exist = ["my-tool", "helper-command", "python"]
test = ["my-tool --help", "my-tool --version 2>&1 | grep -F '1.0.0' >/dev/null", "helper-command --help", "python -c \"import my_tool\""]
```

TOML basic string 中 `\"` 是合法的，标准 parser 应把它解析为普通双引号。为了让多层
shell 更易读，也可以写成：

```toml
test = ["python -c 'import my_tool'"]
```

维护要点：

- 当前 `taf` 项目解析器要求数组写成单行，维护 app 时不要把 `exist` 或 `test` 拆成
  多行 TOML 数组。
- `exist` 放命令名，不放复杂 shell。
- `test` 放短命令，不依赖网络和大型数据。
- version 检查尽量精准，但不要脆弱到上游 banner 微调就失败。
- 对于包含 Python/R/Perl 环境的工具，import check 很有价值。
- 对于包含多个上游辅助脚本的工具，应把关键脚本纳入 smoke。
- `taf check` 只检查 smoke 元数据，不运行容器。真正 smoke 由 Hub/index 自动化执行。

## 版本与 release 策略

版本判断：

```text
<upstream-version>-r<taffish-release>
```

何时保持同一个 release：

- 只是修复 index、taf、官网或文档系统 bug。
- 只是重新运行 index action。
- 只是通过 `metadata-overrides.toml` 为已经发布且不可变的版本补充 index 侧展示元数据或
  上游归属/引用字段。
- 只修正外部目录里同一完整包装版的接口描述，递增 `taffish:revision`，不替换旧修订、不改已发 tag。

何时增加 release：

- Dockerfile 变了。
- `src/main.taf` 变了。
- `taffish.toml` 中影响安装、运行、容器或 smoke 的字段变了。
- 发布包内 README、帮助或接口文件有变更；同步更新接口版本，新完整版本的首份正式描述从修订 1 开始。
- 同一上游版本的 TAFFISH 包装需要修复并重新发布。

何时增加 upstream version：

- 上游软件版本变了，例如 `1.2.7` 到 `1.2.8`。

不要覆盖已发布 tag。官方 index 信任模型依赖 release ref、source commit、容器 digest 和
smoke/trust 记录的稳定性。

## 发布前检查

**核对交付文件。** 在已有仓库的 App 根目录执行：

```sh
git rev-parse --show-toplevel
git status --short --untracked-files=all
git ls-files -- target/ release.md
git diff --check
git diff --cached --check
```

Git 根必须是这个 App 的目录，不能是外层仓库。无 Git 的新项目另行确认目标和建仓授权。复核预计 `git add -A` 的全部差异、未跟踪文件和忽略规则。根 `.gitignore` 忽略 `release.md`，并依次有 `/target/*`、`!/target/.gitkeep`。已跟踪文件不会因忽略而自动退出。确认 `LICENSE` 有正文，`docs/interface.cwl` 与 `target/.gitkeep` 作为普通文件进入拟发布提交。

**核对同版成品。** 以下以薄工具为例；Flow 换成本版命令和真实小输入。构建可能同步依赖，须复查变更。

```sh
taf check
taf build
taf check
cmp docs/interface.cwl target/.taf-my-tool-v1.0.0-r1/docs/interface.cwl
target/taf-my-tool-v1.0.0-r1 --version
target/taf-my-tool-v1.0.0-r1 --help
target/taf-my-tool-v1.0.0-r1 --compile --help
```

**逐后端验证。** 下面以转发 `--help` 的 Docker 项目为例。[复用已有镜像](container-apps.cn.md#本地测试)且未声明 Dockerfile 时，跳过前两行，仍需验证当前项目和构建出的启动器：

```sh
docker build --check -f docker/Dockerfile .
taf build --image --backend docker
taf run --backend docker -- --help
TAFFISH_CONTAINER_BACKEND=docker target/taf-my-tool-v1.0.0-r1 -- --help
```

核对每个声明平台。按 `[smoke]` 在全新断网环境中验证命令和退出码；另用真实 wrapper 验证小输入、输出、失败路径和挂载写回。Podman、Apptainer 等后端需要独立实测，不能从 Docker 结果推断。

对读写管道的工具，分开捕获 stdout 和 stderr，比对实际输出字节及退出码。0.13.2 生成的脚本把自动拉取进度送到 stderr；[拉取失败](troubleshooting.cn.md#ghcr-镜像拉取失败)应在启动容器前停止。

**按目标渠道预演。** 推荐正式版：

```sh
taf publish --release --dry-run
```

预发布加 `--pre`，非默认维护版加 `--no-latest`。只有只发 tag 时才用 `taf publish --dry-run`。预演可能访问远端，不构建、不提交、不推送。正常应为 `outcome: planned` 和 `remote: checked`，且没有跳过或不可用的必需检查。仅确认首包目标未创建时，用 `--create-repo` 预演，可接受 `remote: missing`，由维护者另行建仓。预演通过不代表已发布。

预演不锁定仓库和标签。遇到预检失败或同标签冲突，按[发布恢复](troubleshooting.cn.md#publish-retry)核对已有事务，不能给已有事务临时补加 `--create-repo`。

检查清单：

- `taffish.toml` 无 `TODO`。
- `[upstream]` 记录上游许可证；对学术生信工具，记录已确认的 `citation`、`doi`，以及可选的 `pmid`。
- `docs/help.md` 存在并与 command/image/version 一致。
- 使用 TAFFISH 0.13.0 及以上版本时，待发布提交已包含有效、状态为 `ready` 的 `docs/interface.cwl`，其身份和完整包装版本与本 App 相符。[App 发布指南](app-developer-guide.cn.md#发布)
- `README.md` 与 command/image/version 一致。
- 创建 GitHub Release 时，`release.md` 第一行真实、简洁、无默认占位。
- `src/main.taf` image tag 与 `[container].image` 一致。
- Dockerfile 构建出的镜像包含 smoke 中声明的所有命令。
- 发布预演中的仓库、tag、渠道、构建选项和提交说明符合预期。

## 发布后检查

发布后流程：

1. 有镜像时，确认构建工作流成功、GHCR 可读、各平台 digest 对应已发布提交。
2. 等待 `taffish-index` 更新，查 `index/reports/latest.json` 和 `index/index.json`、`index/packages/<name>.json`、`index/commands/<command>.json`。
3. 按完整包装版核对来源提交、接口来源与修订、镜像、smoke 和信任状态。不要把默认版当成本次发布版。

```sh
taf update
taf info my-tool 1.0.0-r1
taf install --dry-run my-tool 1.0.0-r1
```

若本次发布已成为推荐版，可再用 [`taf search gc-content --compact --json`](index-json-spec.cn.md#compact-query) 检查上例中的关键词能否找到该包。搜索仅查看推荐记录和包级字段，其他版本须按完整 ID 核对。

安装预演通过后，经授权在隔离环境实际安装并调用 `taf-my-tool-v1.0.0-r1`。接口随包或由独立目录提供，以本次索引的选择为准。详见 [App 接口](app-interfaces.cn.md)。

如果 index 失败，先区分：

- App metadata 或 smoke 本身有问题。
- 镜像没有构建成功或 GHCR 不可读。
- Index builder 或 TOML/parser/trust gate 有 bug。

不要在未确认根因时急着发新 app release。Index bug 应修 index，app bug 才修 app。

## 不要做的事

不要：

- 在 `taffish.toml` 中添加工具链不理解的字段。
- 用 `latest` 作为正式 image tag。
- 覆盖已发布 tag。
- 因为 index bug 升 app release。
- 手工编辑 `target/` 构建产物。
- 为了 smoke 通过删除用户可能需要的功能文件。
- 写只能通过 smoke、不能支持真实用户工作流的 Dockerfile。
- 让 smoke 依赖网络、远程数据库、用户凭证或大型测试数据。
- 把上游文档大段复制进 `docs/help.md`。
- 在每个 app README 中混合维护中英文长文。

## Augustus 模板要点

`augustus` 的早期实践可用于理解这些原则：

- `taffish.toml` 接近 `taf new` 结构，只保留工具链理解的字段。
- `src/main.taf` 是薄 wrapper，直接委托上游 `augustus`。
- Dockerfile 保留用户可能需要的 `augustus-data` 和 `augustus-doc`。
- Smoke 先验证功能入口，再验证严格版本。
- `docs/help.md` 说明默认调用、`--`、command mode 和容器信息。
- `README.md` 说明安装、使用、包元数据、容器内容、上游来源和维护检查。
- `release.md` 首行可直接作为 publish message，正文可作为 GitHub Release notes。

不要直接复制旧项目作为新骨架。以同版 `taf new` 为准，补齐英文接口说明、当前工作流和验证证据。
