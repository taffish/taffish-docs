# TAFFISH 快速开始

[English](../en/quick-start.en.md) | [中文](quick-start.cn.md)

**TAFFISH 0.13.2** · [升级与回退](#migration) · [离线安装](#本地与离线安装) · [共享服务器](system-administration.cn.md) · [目录](#目录) · 旧版 [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/quick-start.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/quick-start.cn.md) / [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0)

先在个人账户[安装 TAFFISH](#install)，再[运行 FastQC](#first-run) 验证容器能否启动。无需准备数据或编写脚本。已经装好工具时，可直接[按用途搜索](#find)或[为脚本固定版本](#pin)。

## 你会安装什么

`taf` 查找和安装 App，`taffish` 把 `.taf` 脚本编译为 Shell，`taffish-mcp` 供 AI 客户端连接。安装这三个命令无需容器。

<a id="install"></a>

## 安装 TAFFISH

准备 Bash 或 Zsh 和 `curl`。支持 Apple Silicon Mac（macOS 15 及以上）和 Linux x86-64（glibc 2.17 及以上、`tar`、`gzip` 和[相应内核能力](troubleshooting.cn.md#linux-runtime)）。

**Linux 用户请先阅读[随包运行时条款](https://github.com/taffish/taffish/blob/v0.13.2/licenses/LISPWORKS-RUNTIME.txt)。** 第 2 版条款规定，安装或使用即表示接受。安装器告知后直接继续。不同意时请勿安装或使用。

**选择安装范围**。已有安装请先看[升级步骤](#migration)。

- **个人安装（推荐）** 仅供当前账户使用，无需管理员权限。下方两条命令任选一条，均从 `v0.13.2` 标签取脚本，下载成功后安装[同版平台包](https://github.com/taffish/taffish/releases/tag/v0.13.2)。先确认所选站点已提供该标签和对应平台包。
- **系统级安装** 供整台设备上的所有用户使用，需要管理员权限。固定安装 0.13.2 请按[系统管理员指南](system-administration.cn.md#系统级安装-taffish)操作。使用 `main` 上的安装器时，请选择[主仓库中的全局安装命令](https://github.com/taffish/taffish/blob/main/README-CN.md#标准安装)。

即使核心程序已全局安装，`taf` 仍默认管理个人 App。管理共享 App 时请显式加上 `--system`，详见[安装范围示例](#选择用户级或系统级-scope)。

标准个人安装在交互式 Bash 或 Zsh 中按需补齐 `PATH`，并默认链接[随包 Skill](agent-skill.cn.md)。在末尾的 `)` 前加 `--no-modify-path` 或 `--no-skill` 可分别跳过并记住选择。加 `--dry-run` 可在下载脚本后预览安装计划。

<a id="github"></a>

**GitHub**

```sh
(f=$(mktemp) && trap 'rm -f "$f"' EXIT && curl -fsSL -o "$f" https://raw.githubusercontent.com/taffish/taffish/v0.13.2/install/install-taffish.sh && sh "$f" --user --version 0.13.2)
```

<a id="gitee"></a>

**Gitee** 适合访问 GitHub 较慢的网络。首次创建配置时使用中国镜像，已有配置默认保留。

```sh
(f=$(mktemp) && trap 'rm -f "$f"' EXIT && curl -fsSL -o "$f" https://gitee.com/taffish-org/taffish/raw/v0.13.2/install/install-taffish.gitee.sh && sh "$f" --user --version 0.13.2)
```

默认 `auto` 检查归档和程序两层摘要。要求两层都验签时，请准备 `gpg` 和 `gpgv` 并加 `--verify gpg`。载荷验签不认证脚本本身，严格部署请先[独立核实脚本来源](security-model.cn.md#安装器与镜像行为)。

<a id="path"></a>

### 设置命令路径

**打开新终端**，核对命令路径和版本。

```sh
command -v taf
taf --version
```

**个人安装** 默认应指向 `$HOME/.local/bin/taf`，显示版本 `0.13.2`。若使用默认路径并想继续使用原终端，可先执行下面一行，再核对一次。

```sh
export PATH="$HOME/.local/bin:$HOME/.local/share/taffish/bin:$PATH"
```

**系统级安装** 默认应指向 `/usr/local/bin/taf`。若要在个人账户下试用 FastQC，请先将[个人 App 目录加入 PATH](system-administration.cn.md#系统与用户混合部署)。自定义目录或跳过自动设置时，请按安装器提示[手动设置路径](troubleshooting.cn.md#path)。

若只出现 `update=warning`，核心已安装。检查网络后，个人安装重试下方的 `taf update --user`，系统级安装由管理员重试 `sudo taf update --system`。其他情况见[安装后警告](troubleshooting.cn.md#post-install)。

<a id="first-run"></a>

### 首次运行 FastQC

准备 Git、网络和可用的 Docker、Podman 或 Apptainer。在项目目录中用普通账户逐行运行，出错时先停下处理。最后一行启动容器，首次可能下载镜像。容器默认还会[挂载家目录](security-model.cn.md#容器运行边界)。

本例为当前账户安装 FastQC。第一行补建个人目录和 Apptainer 缓存，第二行刷新个人索引。仅当个人安装已显示 `doctor=ok` 或 `update=ok` 时，才可据此跳过对应行。若 `taf list --user` 已列出此版本，跳过安装行。

```sh
taf doctor --init --user
taf update --user
taf install --user fastqc 0.12.1-r1
taf-fastqc-v0.12.1-r1 -- --version
```

预期输出 `FastQC v0.12.1`。这里的 `0.12.1` 是 FastQC 版本，`r1` 是封装修订号。第一个 `--` 将 `--version` 交给容器里的工具。运行 `taf-fastqc-v0.12.1-r1 --version` 则查看封装版本。

若最后一步失败，先用 `taf-fastqc-v0.12.1-r1 --version` 核对启动器。能显示封装版本时，继续查[容器后端](#容器后端)和[镜像下载](troubleshooting.cn.md#ghcr-镜像拉取失败)。看不到命令时先查[路径和安装范围](troubleshooting.cn.md#path)。

**预览带输入文件的命令。** 即使本版没有结构化参数资料，也可以查看封装帮助，预览使用 `reads.fq.gz` 的命令。

```sh
taf-fastqc-v0.12.1-r1 --help
taf-fastqc-v0.12.1-r1 --compile fastqc reads.fq.gz
```

检查生成脚本中的镜像标签、挂载目录和输入路径。`--compile` 只打印脚本，不会拉取镜像或检查数据。需要逐项查参数时，可用 [Scanpy 示例](app-interfaces.cn.md)了解如何查阅指定版本的资料。预览时省略直接运行用来分隔启动器选项的 `--`，保留程序本身需要的分隔符。遇到空格或括号，先看[包装器参数对照](taf-script-tutorial.cn.md#wrapper-calls)。

## 目录

| 我想做什么 | 对应步骤 |
| --- | --- |
| 初次使用 | [三个命令](#你会安装什么) · [个人安装](#install) · [设置路径](#path) · [运行 FastQC](#first-run) |
| 尝试其他安装方式 | [运行 Augustus](#首次运行-augustus) · [其他方式](#其他安装方式) · [离线安装](#本地与离线安装) · [选择范围](#选择用户级或系统级-scope) |
| 找到并使用工具 | [检查环境](#检查环境) · [更新索引](#更新-hub-索引) · [按用途搜索](#find) · [选版和安装](#pin) · [运行](#运行已安装-app) |
| 管理已安装版本 | [核心升级与回退](#migration) · [维护 App](#维护已安装-app) · [列出、定位和卸载](#列出定位和卸载-app) |
| 配置环境 | [容器](#容器后端) · [配置与镜像源](#运行时配置与镜像源) · [补全和 Vim](#shell-自动补全和-vim-文件) · [网络](#网络说明) |
| 继续探索 | [查看 Flow](#查看-flow-路线) · [继续阅读](#继续阅读) |

## 其他安装和使用示例

### 首次运行 Augustus

也可以按索引推荐安装 Augustus。先比较推荐版本和个人安装列表：

```sh
taf update --user
taf search --user augustus
taf info --user augustus
taf list --user
```

若已安装推荐版本，跳过下面的预览和安装：普通安装即使加了 `--dry-run` 也会拒绝已有版本。若索引没有推荐，用 `taf list --online --json` 查看该包的 `versions`，再[指定完整版本](#安装-app)。

只有在索引有推荐且尚未安装该版本时，才按下面两步操作。先预览：

```sh
taf install --user --dry-run augustus
```

确认计划后再安装：

```sh
taf install --user augustus
```

已有多个版本时，`taf-augustus` 可能指向另一个本地版本。要固定运行某一版，请使用[带版本的命令](#运行已安装-app)。在分析目录中可先用 `taf-augustus --compile --help` 查看生成的脚本，再运行：

```sh
taf-augustus -- --help
```

看到 **AUGUSTUS 自己的帮助**，就说明工具已经运行。第一个 `--` 让外层命令把
`--help` 交给容器中的 AUGUSTUS。若本机还没有镜像，容器后端需要能访问镜像仓库。
如果容器没有启动，请看[容器后端](#容器后端)。

### 其他安装方式

共享服务器请先阅读[管理员指南](system-administration.cn.md)，按同版脚本使用 `--system`。

使用 Apptainer 时，共享启动器不等于已缓存镜像。只有系统和个人缓存都找不到对应的 SIF 时，才需要可写的缓存位置。参见 [Apptainer SIF 缓存权限说明](troubleshooting.cn.md#apptainer-提示-no-writable-apptainer-image-directory-found)。

**仅适用于 0.11.0。** 该版 Apple Silicon 程序需要 [Homebrew 的 `zstd`](troubleshooting.cn.md#macos-上-taffish-找不到运行库)。如果未登录 Gitee 时下载单个二进制文件遇到
HTTP 403，可将 [v0.11.0 标签归档](https://gitee.com/taffish-org/taffish/repository/archive/v0.11.0.tar.gz)
保存为 `taffish-v0.11.0.tar.gz`，并将[同一标签的安装器](https://gitee.com/taffish-org/taffish/raw/v0.11.0/install/install-taffish.gitee.sh)
下载到同一目录。确认本机有 GPG 后执行：

```sh
sh install-taffish.gitee.sh --user --archive taffish-v0.11.0.tar.gz --verify gpg
```

用 `"$HOME/.local/bin/taf" --version` 确认输出为 `0.11.0`，然后按 [0.11.0 指南](https://github.com/taffish/taffish-docs/blob/v0.11.0/zh/quick-start.cn.md)继续。

<a id="安装本地-0120-候选"></a>

### 本地与离线安装

0.13.2 两个平台包均内置 Han Lisp 0.5.1 和所需运行时，无需另装 Lisp 或编译器。

| 平台 | 完整平台包 | 解包工具 |
| --- | --- | --- |
| Apple Silicon，macOS 15 或更新版本 | `taffish-0.13.2-darwin-arm64.tar.xz` | 系统 `/usr/bin/tar` |
| x86-64 Linux，glibc 2.17+，另核对内核能力 | `taffish-0.13.2-linux-amd64.tar.gz` | `tar` 和 `gzip` |

macOS 包不再需要 Homebrew 或 `zstd`。但从 0.11.0 升级时，请保留旧 `zstd` 直到
升级完成：若没有旧收据，安装器可能需要运行旧命令来核实身份。Mac 上浏览器下载的包即使验签通过也可能被系统拦截。离线部署可在可信联网主机用 `curl` 下载，再传入目标机。

**在联网机上只下载，不执行。** 在空目录中保存安装脚本。例如：

```sh
curl -fsSL https://raw.githubusercontent.com/taffish/taffish/v0.13.2/install/install-taffish.sh -o install-taffish.sh
```

也可下载[同版 Gitee 脚本](https://gitee.com/taffish-org/taffish/raw/v0.13.2/install/install-taffish.gitee.sh)，同样保存为 `install-taffish.sh`。独立核对脚本来源，包签名不覆盖脚本。从[同一标签的包目录](https://github.com/taffish/taffish/tree/v0.13.2/target/packages-0.13.2)取得目标平台整包、`ARCHIVE-SHA256SUMS`、`ARCHIVE-SHA256SUMS.asc` 和 `TAFFISH-RELEASE-KEY.asc`，与脚本一起传到目标机的同一目录。

**在目标机上安装。** 先确认 `gpg` 和 `gpgv` 可用。Linux 上请先在下方命令末尾加 `--show-runtime-license`，验签并[查看运行时条款](system-administration.cn.md#本地安装与运行时条款)后退出。确认接受后，再运行原命令：

```sh
sh install-taffish.sh --local --version 0.13.2 --user --verify gpg
```

`--local` 使用本地整包，跳过安装后的索引更新。`--verify gpg` 要求归档和程序清单的签名均有效，并分别在解包和安装程序前核对摘要。

Gitee 在线安装器自动按顺序合并 macOS 分片，再校验整包。缺片即停止，不切换到 GitHub。GitHub 和 Linux 使用整包。`--local` 不能直接读取 `.parts`，请先按清单校验分片并依序合并。若整包已改名，在 `--local` 后加 `--archive /path/to/file`，校验文件仍与包相邻。

安装后[设置命令路径](#设置命令路径)，[核对三个命令](troubleshooting.cn.md#path)，再运行 `taf doctor --user`。Linux 另查[运行时要求](troubleshooting.cn.md#linux-runtime)。没有本地索引时，等联网后执行 `taf update --user` 再搜索。离线运行容器 App 还要提前备好 App、依赖和镜像。

## 选择用户级或系统级 Scope

本快速开始后续使用 user scope。支持 scope 的 `taf` 命令即使在核心二进制系统级安装后，
每次调用时仍默认使用 `--user`。

管理员维护共享状态时必须始终显式使用 `--system`。若系统已安装推荐版本，跳过安装行：

```sh
sudo taf update --system
taf search --system fastqc
sudo taf install --system fastqc
taf list --system
```

在部署共享 app、全局 shell/编辑器集成或 HPC 后端前，请先阅读
[TAFFISH 系统管理员指南](system-administration.cn.md)。

## 检查环境

运行：

```sh
taf doctor --user
```

当前安装器通常会在安装时初始化标准 TAFFISH 目录。如果是手动安装或修复安装，可以初始化缺失目录：

```sh
taf doctor --init --user
```

`taf doctor` 会检查路径和常见命令，例如 `git`、`docker`、`podman`、
`apptainer` 和 `taffish`。不是所有可选工具都必须安装。如果你只使用 Docker，
就不需要同时安装 Podman。

除非显式传入 `--init`，否则 `taf doctor` 只读。检查本地索引缓存
用 `taf doctor index`；检查已安装的应用可用 `taf doctor hub augustus`。用
`taf config language` 查看语言设置；只想临时看中文帮助可运行
`TAFFISH_LANGUAGE=zh taf --help`。中英文均内置，下载镜像源不决定界面语言。

## 更新 Hub 索引

本地 `taf` 命令从本地缓存的 TAFFISH Hub index 安装 app。第一次使用前先更新：

```sh
taf update --user
```

它默认下载官方静态索引，并写入当前 TAFFISH 数据目录。索引声明参数库时，CLI 还会尝试核验小清单，不下载全部资料、不改动已安装的 App。清单失败和主索引失败的处理不同，见[故障排查](troubleshooting.cn.md#taf-update-失败)。

如果网络不稳定，或者要测试其他 index：

```sh
taf update --url INDEX_URL
```

也可以用 `TAFFISH_INDEX_URL` 覆盖默认 index URL。

<a id="find"></a>

## 查找 app

不知道工具名时，先用任务关键词搜索。第一行显示至多三个匹配项，再试试按名称查找。

```sh
taf search 'quality control' --compact --limit 3
taf search augustus
taf search blast
```

从 0.13.1 起，`taf search` 还会检索推荐版本的摘要、描述、关键词和分类等字段。给出多个关键词时，每个都须匹配。给第一行加 `--json` 可查看 `matched_fields`，了解命中了哪些元数据。结果取决于本地索引，脚本不要默认取第一项。核对旧版请用 `taf info`。

查看 app 信息：

```sh
taf info augustus
taf info taf-augustus
```

列出本地 index 缓存中的在线 app：

```sh
taf list --online
```

列出本地已经安装的 app：

```sh
taf list
```

<a id="pin"></a>

## 安装 app

先比较三种选版方式。以下命令都不安装 App。若个人范围已安装 `gget 0.30.8-r1`，跳过最后一行：

```sh
taf info gget
taf info gget 0.30.8
taf install --dry-run gget 0.30.8-r1
```

| 输入 | 如何确定版本 |
| --- | --- |
| `gget` | 查看当前索引推荐。没有推荐时，查看已收录版本并明确选择。 |
| `gget 0.30.8` | 只比较上游版本恰好为 `0.30.8` 的记录。若有 `r1` 和 `r2`，选 `0.30.8-r2`，即使推荐版本已是 `0.30.9-r1`。 |
| `gget 0.30.8-r1` | 固定第一次包装。复现旧分析时，用记录中的完整版本。 |

`taf info` 和普通索引安装 `taf install` 支持只写上游版本。按原文精确匹配，预发布版也可指定，修订号按数字比较（`r10` 高于 `r2`）。没有匹配就报错。本地查询、修复、卸载、依赖和 MCP 需指定完整版本。各入口的[选版规则](index-json-spec.cn.md#select-release)有具体示例。

**保存脚本要用的版本。** 在 0.13.2 中，精简查询同时给出选择结果和下次可传入的参数。

```sh
taf info gget 0.30.8 --compact --json
```

若索引中有上表的三个版本，`latest` 可能为 `0.30.9-r1`，本次选中的 `version_id` 为 `0.30.8-r2`。把 `version_id` 原样写入分析记录。下次要选中相同版本时，使用返回的 `selector`，本例可运行 `taf info gget 0.30.8-r2` 复核。以小写 `v` 或 `-` 开头的 ID 需要额外前缀，请直接复制 `selector`。省略 `--compact` 时，原有 JSON 格式保持不变。[精简查询字段](index-json-spec.cn.md#compact-query)

下面是[首次运行 Augustus](#首次运行-augustus)中安装命令的几种写法，任选其一。已安装目标版本时请跳过这组示例。首次安装时，在所选命令的 `install` 后加 `--dry-run` 预览，确认后再去掉该选项。

按本地索引推荐安装：

```sh
taf install augustus
```

也可以使用命令名：

```sh
taf install taf-augustus
```

安装精确版本（任选一种写法）：

```sh
taf install augustus 3.5.0-r1
```

或者使用带版本号的命令名：

```sh
taf install taf-augustus-v3.5.0-r1
```

如果目标版本声明了依赖，`taf install` 会先安装依赖。

安装尚未发布到公开 Hub 的私有/本地 TAFFISH app 项目：

```sh
taf install --from /path/to/my-private-tool
taf list
taf which taf-my-private-tool
```

`taf install --from` 会读取本地项目的 `taffish.toml`、检查项目、把当前工作树
复制到选定的 TAFFISH home、构建带版本的 command wrapper，并把来源记录为
`[local-project] <PROJECT-ROOT>`。路径可以是项目根目录，也可以是项目内任意
子目录。这个模式不需要先运行 `taf update`，也不会自动安装依赖。

## 运行已安装 app

TAFFISH app 命令就是普通 shell 命令。例如：

```sh
taf-augustus -- --help
taf-augustus -- --species=help
taf-augustus -- --species=human genome.fa
```

开头的 `--` 让 wrapper 不再处理 `--help` 这类选项。上面三个示例都是在容器中
运行 `augustus`，并把所列选项传给它。最后一个示例需要当前工作目录中有名为
`genome.fa` 的 FASTA 文件。

这个 app 也支持命令模式：`taf-augustus echo 1` 会在容器中运行 `echo 1`，
既不会在宿主机上执行 `echo`，也不会把 `echo 1` 当作参数传给 AUGUSTUS。

安装后的命令通常包括：

```text
taf-<name>                  非版本化别名
taf-<name>-v<version>-r<N>   精确版本命令
```

非版本化别名指向该命令**本地已安装**的最新版本，不一定等于 index 推荐版本。

<a id="migration"></a>

## 升级与回退

**从 0.13.1 升级。** 一起升级 `taf`、`taffish` 和 `taffish-mcp`。在 Linux 上使用旧版 `taf build` 前，先备份包含非 ASCII 文本的 Flow `taffish.toml`。若已截断，请[从可靠副本恢复](troubleshooting.cn.md#flow-manifest)，升级本身不会修复文件。

**从 0.13.0 升级。** 请用目标版安装器，原版脚本只能识别 0.13.0 包中的 Skill。标准个人安装默认保留配置、按需补齐 `PATH`；自行管理启动文件时加 `--no-modify-path`。升级核心不升级 App，请[单独维护 App](#维护已安装-app)。

1. 升级或回退前，先停止对每份共用历史文件的所有写入。`taf history --path` 只显示默认文件，另查各封装的 `TAF_HISTORY_FILE`。备份历史文件，检查在原路径后追加 `.lock` 得到的锁文件（如 `history.jsonl.lock`）。名称含方括号或反斜杠时，如有转义副本也要保留。超时不要直接删锁。
2. 若 0.12.0 个人数据目录的 `bin` 链接指向目录外，在数据目录内新建独立目录，避开受管子目录。只复制 `<home>/apps/<package>/<version-id>/install.json` 列出的版本启动器和默认启动器中的普通文件，保留执行权限。改指新目录后，通过链接测试两类命令，再决定如何处理原件。
3. 使用目标版本的[安装器](#install)，沿用原范围和路径。加 `--dry-run` 预览，确认后去掉该选项执行。离线升级用 `--local --verify gpg`。核对三个命令的路径、版本和[收据摘要](troubleshooting.cn.md#receipt)。
4. 用 0.13.2 安装器升级时，如需更新副本但不创建新链接，每次加 `--skill-links none`。该选项会取消先前的禁用选择。要沿用已记住的 `--no-skill`，省略所有 Skill 选项。两种情况都保留已有链接。刷新[随包 Skill](agent-skill.cn.md)，重连各 MCP 客户端，核实实际加载的副本和模式。回退到 0.13 之前的版本时不要给旧安装器传 Skill 选项；既有链接仍可能启动旧服务。
5. 升到 0.13.2 后，[标准启动器通常无需重建](troubleshooting.cn.md#old-output)。检查 `TAFFISH` 指向的编译器，未设置时用 `command -v taffish` 核对。**已导出的 Shell 脚本应从原 `.taf` 重新生成**，才能采用新的[镜像拉取行为](container-apps.cn.md#image-pulls)。使用 `taf run -b` 的 Flow 还要核对[子步骤后端](container-apps.cn.md#backend-selection)。

## 维护已安装 app

`taf update` 和 `taf upgrade` 都不升级核心或 Skill。先运行 `taf update`，用 `taf outdated --json` 分别查看软件和[参数资料](app-interfaces.cn.md)。只更新资料时，用 `taf upgrade --interfaces APP SELECTOR` 预览[单个完整版本](#pin)，或用 `taf upgrade --interfaces --all-installed` 预览所有已安装版本。确认后加 `--yes`。没有资料不代表 App 无法运行。

预览安装 index 中的全部 app：

```sh
taf install --all
taf install --all --tools
taf install --all --flows
```

`taf install --all` 默认只是 dry-run。加上 `--yes` 才会真正安装计划中的 app：

```sh
taf install --all --tools --yes
```

检查本地已安装 Hub app 是否有更新版本：

```sh
taf update
taf outdated
taf outdated --json
```

预览或执行升级：

```sh
taf upgrade
taf upgrade --yes
```

`taf upgrade` 默认也是 dry-run。它会用本地安装元数据和当前本地 index 比较，
所以建议先运行 `taf update`。通过 `taf install --from` 安装的本地/私有 app
不会被公开 index 中的版本静默替换。

批量安装和升级以本地 index 的默认推荐 `latest` 为目标，而不是
最近发布的 tag；不会自动降级。`prune` 只在该推荐版本已安装、同源且验证通过时
清理能可靠判定更旧的版本。推荐目标缺失或安装证据不充分时会保护相应的包，而不是
按本地版本号猜测。清理操作不会核查 Flow 固定依赖，使用 `upgrade --prune-old` 时也须自行检查。先预览：

```sh
taf prune
taf prune --kind flow
```

只对已审核的命令加 `--yes` 执行。

`taf uninstall`、`taf upgrade --prune-old` 和 `taf prune` 只删除 TAFFISH app
源码、元数据、参数资料和启动器，不会删除共享的 Docker、Podman、Apptainer 或 SIF 镜像缓存。

## 列出、定位和卸载 app

列出本地安装：

```sh
taf list
```

查看安装路径：

以下命令假设你选装了 `3.5.0-r1`。安装推荐版时，请换成 `taf list` 返回的实际版本。核对 `launcher_file` 和 `command -v` 所指文件是否一致；系统层级查询加 `--system`。

```sh
taf which taf-augustus-v3.5.0-r1 --json
command -v taf-augustus-v3.5.0-r1
```

预览卸载一个版本：

```sh
taf uninstall taf-augustus-v3.5.0-r1 --dry-run
```

当多个版本匹配时，必须指定完整 ID 或精确命令名。核对目标后再去掉 `--dry-run`。

## 容器后端

大多数生信 tool app 会在容器中运行。TAFFISH 可以根据 app 和本地环境使用
Docker、Podman 或 Apptainer。

常见检查：

```sh
docker run --rm hello-world
podman run --rm hello-world
apptainer --version
```

你只需要安装自己打算使用的后端。在 HPC 或共享 Linux 服务器上，Apptainer
通常更合适；在个人电脑上，Docker 或 Podman 通常更简单。

如果是系统级安装并使用 Apptainer，需要区分 app 命令可见性和 SIF 镜像缓存权限。
普通用户看到 `no writable apptainer image directory found` 时，见
[Apptainer SIF 缓存 FAQ](troubleshooting.cn.md#apptainer-提示-no-writable-apptainer-image-directory-found)。

对于已经安装好的 `taf-*` 命令，或者直接使用 `taffish` 编译时，可以设置
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker`，在运行时强制通用
`<container:...>` 标签使用指定后端：

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-augustus-v3.5.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-augustus-v3.5.0-r1 --compile --help
```

这个环境变量不会覆盖显式的 `<docker:...>`、`<podman:...>` 或
`<apptainer:...>` 标签。本地项目运行时，`taf run --backend ...` 的优先级
高于这个环境变量。从 0.13.2 起，显式请求沿自动编译的内联调用逐层传递，即使父级没有容器。若某步骤必须使用其他后端，在它的标签中写明具体后端。

TAFFISH `0.9.0` 还支持 backend-specific container runtime arguments。app
自身运行需求应使用结构化 `.taf` 标签参数，例如某个 app 本身需要 GPU：

```taf
<container:ghcr.io/taffish/my-gpu-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
  my-gpu-tool --help
```

机器、站点或单次运行差异则使用运行时环境变量，不应写进 app 实现：

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_APPTAINER_RUN_ARGS="--bind /scratch:/scratch" taf-my-tool ...
```

简言之：app 特有运行需求写进 `.taf`；本地执行策略放进环境变量。

如果容器后端在 app 启动前就报错，先检查后端本身。例如：

```sh
podman system df
podman ps -a
podman machine list
```

如果 Podman 报 `crun: create keyring ... Disk quota exceeded`，见
[Podman machine 或 crun 报错](troubleshooting.cn.md#podman-machine-或-crun-报错)。
这可能是 Linux keyring quota 限制，不一定是文件系统磁盘空间不足。

普通 CLI 默认把用户家目录和当前工作目录挂载到容器内的相同路径。请从项目、数据或临时目录运行，避免从 `/usr/bin` 或 `/usr/local/bin` 运行而遮住镜像里的工具。换目录不会取消家目录挂载，详见[容器运行边界](security-model.cn.md#容器运行边界)。

TAFFISH 仍然会使用 app package 中声明的容器镜像，通常是 GHCR。镜像配置目前
覆盖 index 下载和 app 仓库 clone；运行 app 的机器仍然需要能访问对应容器镜像。

## 运行时配置与镜像源

`taf` 提供一个很小的运行时配置文件，用来稳定支持镜像源和自定义来源。

默认配置路径：

```text
用户级 = ~/.local/share/taffish/config.toml
系统级 = /opt/taffish/config.toml
```

查看当前生效配置：

```sh
taf config --user
taf config path --user
```

GitHub 安装器默认跳过配置初始化。Gitee 安装器在文件缺失时创建 `china` 配置。切换下载站点会保留已有配置。若实际索引地址与预期不同，再查 `TAFFISH_INDEX_URL`。只有上述路径还没有文件且需要写入 GitHub 配置时，才运行下面的命令。

```sh
taf config init --user --github
```

新建配置时也可以改用 `--china` 选择中国镜像。已有文件时，先检查并备份。仅在有意替换整个个人配置时使用下面的 `--force`。

```sh
taf config init --user --china --force
taf update --user
```

中国镜像 profile 是一个模板：

```toml
schema_version = "taffish.config/v1"
profile = "china"
language = "auto"

[index]
url = "https://gitee.com/taffish-org/taffish-index/raw/main/index/index.json"

[[source.rewrite]]
from = "https://github.com/taffish/"
to = "https://gitee.com/taffish-org/"
enabled = true
```

`[index].url` 控制 `taf update` 从哪里下载静态 index。`[[source.rewrite]]`
会在 `taf install` clone app 仓库时重写 canonical app 仓库 URL。这也让内部镜像
成为可能：同步 app 仓库和 index schema 后，直接编辑 `config.toml`，让 `from`
指向 canonical GitHub 前缀，让 `to` 指向内部 Git 服务前缀。

## Shell 自动补全和 Vim 文件

安装器会把 shell 自动补全文件和 Vim 语法文件复制到 TAFFISH home，但不会自动启用它们。

用户级安装时，补全文件通常位于：

```text
~/.local/share/taffish/share/completions
```

Bash 示例：

```sh
source ~/.local/share/taffish/share/completions/bash/taf
source ~/.local/share/taffish/share/completions/bash/taffish
```

Zsh 示例：

```sh
fpath=(~/.local/share/taffish/share/completions/zsh $fpath)
autoload -Uz compinit
compinit
```

Fish 示例：

```sh
mkdir -p ~/.config/fish/completions
cp ~/.local/share/taffish/share/completions/fish/taf.fish ~/.config/fish/completions/
cp ~/.local/share/taffish/share/completions/fish/taffish.fish ~/.config/fish/completions/
```

Vim 语法文件通常位于：

```text
~/.local/share/taffish/share/vim
```

将 `syntax/taf.vim` 和 `ftdetect/taf.vim` 复制到对应的 Vim 或 Neovim 用户 runtime。
系统级启用方式见 [系统管理员指南](system-administration.cn.md)。

## 网络说明

如果你的环境访问 GitHub 不稳定：

- 稍后重试 `taf update`；
- 配置系统代理或 Git 代理；
- 初始化中国镜像 profile，或用 `taf update --url <INDEX-URL>` 做一次性 index 覆盖；
- 确认运行 app 的机器可以访问 GHCR 镜像。

## 查看 Flow 路线

在 [TAFFISH Flow 门户](https://taffish.github.io/zh/flows/)选择分析任务，查看各条路线使用的 App 和版本。下面的 RNA-seq 案例可以对照流程步骤、输出文件和报告。

- [RNA-seq Flow Family 门户](https://taffish.github.io/rnaseq-flows/)
- [Yeast 标准报告](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/rnaseq_report.html)
- [报告解读手册](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/report_interpretation.html)

RNA-seq 专题站仍然是当前最完整的公开 flow-family 案例。它覆盖参考基因组准备、
基于 Salmon 的表达定量、差异表达、富集分析、可选 alignment/count/QC 证据路线、
无参模式，以及最终报告生成。这些页面展示的是如何把已安装的 `taf-*` 命令组合成
command-level reproducible 的轻量 flow，而不是替代传统 workflow engine。

## 继续阅读

- [什么是 TAFFISH](taffish.cn.md)
- [TAFFISH 系统管理员指南](system-administration.cn.md)
- [TAFFISH app 开发者指南](app-developer-guide.cn.md)
- [容器化 app 最佳实践](container-apps.cn.md)
- [Flow 与依赖指南](flow-dependencies.cn.md)
- [故障排查](troubleshooting.cn.md)
- [从源码构建](https://github.com/taffish/taffish/blob/main/docs/dev/zh-CN/build-from-source.md)
