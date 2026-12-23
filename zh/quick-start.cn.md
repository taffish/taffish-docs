# TAFFISH 快速开始

[English](../en/quick-start.en.md) | [中文](quick-start.cn.md)

**适用版本为 TAFFISH 0.13.0。** 请用 `taf --version` 核对本机版本，并查阅 [Core 发布页](https://github.com/taffish/taffish/releases)。仍在使用 0.12.0 时，请参阅[对应文档](https://github.com/taffish/taffish-docs/tree/v0.12.0)。

本页先[安装 TAFFISH](#install)，再用固定版本的 FastQC 验证容器调用。不需要输入数据或编写 `.taf` 脚本。已有安装请先看[升级与回退](#migration)。

## 目录

- [你会安装什么](#你会安装什么)
- [安装 TAFFISH](#install)
  - [设置命令路径](#设置命令路径)
  - [首次运行 FastQC](#首次运行-fastqc)
  - [首次运行 Augustus](#首次运行-augustus)
  - [其他安装方式](#其他安装方式)
  - [本地与离线安装](#本地与离线安装)
- [选择用户级或系统级 Scope](#选择用户级或系统级-scope)
- [检查环境](#检查环境)
- [更新 Hub 索引](#更新-hub-索引)
- [查找 app](#查找-app)
- [安装 app](#安装-app)
- [运行已安装 app](#运行已安装-app)
- [升级与回退](#migration)
- [维护已安装 app](#维护已安装-app)
- [列出、定位和卸载 app](#列出定位和卸载-app)
- [容器后端](#容器后端)
- [运行时配置与镜像源](#运行时配置与镜像源)
- [Shell 自动补全和 Vim 文件](#shell-自动补全和-vim-文件)
- [网络说明](#网络说明)
- [查看 Flow 路线](#查看-flow-路线)
- [继续阅读](#继续阅读)

## 你会安装什么

用 `taf` 从 TAFFISH Hub 查找和安装 app。安装后，每个 app 都有自己的 shell 命令，
例如 `taf-fastqc`。安装器还提供 `taffish`（把 `.taf` 脚本编译成 shell）和 `taffish-mcp`（供 AI 客户端使用）。安装这三个核心命令不依赖容器。安装 Hub App 需要 Git，运行此例需要可用的 Docker、Podman 或 Apptainer。

<a id="install"></a>

## 安装 TAFFISH

**从 GitHub 或 Gitee 安装 [TAFFISH 0.13.0](https://github.com/taffish/taffish/releases/tag/v0.13.0)。** 两个示例都从 `v0.13.0` 标签获取安装脚本，并指定下载同版平台包。`main` 不是固定版本。已有同版文件可按[离线步骤](#本地与离线安装)操作。

Apple Silicon Mac 需 macOS 15 或更新版本。x86-64 Linux 需 glibc 2.17 或更新版本及[相应内核能力](troubleshooting.cn.md#linux-runtime)。

**Linux 用户请先阅读[随包运行时条款](https://github.com/taffish/taffish/blob/v0.13.0/licenses/LISPWORKS-RUNTIME.txt)。** 0.13.0 的第 2 版条款规定，安装或使用即表示接受。安装器显示告知后会直接继续。不同意时请勿安装或使用。

标准个人安装还会把[随包 Skill](agent-skill.cn.md)链接至 `~/.agents/skills/` 和 `~/.claude/skills/`。如不需要，可在安装脚本的 `sh` 命令加 `--no-skill`，安装器会记住选择。`--skill-links none` 则更新副本、本次不新建链接，并取消此前的禁用。两者都保留已有链接。

**通过 GitHub 个人安装。** 请整段执行，下载成功后才运行脚本。加 `--dry-run` 可先预览路径。默认 `auto` 要求两层摘要校验。若要求两层均验签，请安装 `gpg`、`gpgv` 并加 `--verify gpg`。

```sh
(
  installer=$(mktemp "${TMPDIR:-/tmp}/taffish-install.XXXXXXXX") || exit 1
  trap 'rm -f "$installer"' EXIT
  curl -fsSL -o "$installer" https://raw.githubusercontent.com/taffish/taffish/v0.13.0/install/install-taffish.sh &&
    sh "$installer" --user --version 0.13.0
)
```

安装器优先取 GitHub Release 附件；所需文件无法取得时才重试同一标签的 raw 文件。摘要、签名或公钥指纹不符时停止。载荷验签不认证脚本本身；有严格要求时先独立核实脚本来源，见[安全模型](security-model.cn.md)。

### 设置命令路径

用户级安装将核心命令和 app 命令放在两个目录中。安装器不会修改 shell 配置，
请先在当前终端把这两个目录加入 `PATH`：

```sh
export PATH="$HOME/.local/bin:$HOME/.local/share/taffish/bin:$PATH"
```

这条 `export` 只影响当前 shell 及其子进程，不会为今后的终端保存设置。要持久生效，
把同一行加入 `~/.zshrc`（Zsh）或 `~/.bashrc`（交互式 Bash）。Bash 登录 shell 应改放
`~/.bash_profile`，或让该文件加载 `~/.bashrc`。新开终端后，检查实际使用的版本：

```sh
command -v taf
command -v taffish
command -v taffish-mcp
taf --version
taffish --version
taffish-mcp --version
```

默认个人安装时，三个路径应在 `$HOME/.local/bin`，版本均为 `0.13.0`。若路径或构建身份存疑，先[核对安装收据](troubleshooting.cn.md#receipt)。

### 首次运行 FastQC

先补建缺少的个人目录，再联网刷新索引并安装指定版本。使用系统级 Core 的新用户也能由此获得个人 Apptainer 缓存。若 `taf list --user` 已列出这个版本，跳过安装行。最后一行会启动容器，首次运行可能需要下载镜像。请在项目目录中以普通用户运行，注意默认也会[挂载家目录](security-model.cn.md#容器运行边界)。

```sh
taf doctor --init --user
taf update --user
taf install --user fastqc 0.12.1-r1
taf-fastqc-v0.12.1-r1 -- --version
```

预期输出 `FastQC v0.12.1`。这里的 `0.12.1` 是 FastQC 版本，`r1` 是封装修订号。第一个 `--` 将 `--version` 交给容器里的工具。运行 `taf-fastqc-v0.12.1-r1 --version` 则查看封装版本。

**预览带输入文件的命令。** 即使本版没有结构化参数资料，也可以查看封装帮助，预览使用 `reads.fq.gz` 的命令。

```sh
taf-fastqc-v0.12.1-r1 --help
taf-fastqc-v0.12.1-r1 --compile fastqc reads.fq.gz
```

检查生成脚本中的镜像标签、挂载目录和输入路径。`--compile` 只打印脚本，不会拉取镜像或检查数据。需要逐项查参数时，可用 [Scanpy 示例](app-interfaces.cn.md)了解如何查阅指定版本的资料。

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

**通过 Gitee 个人安装。** 若 GitHub 访问不便，可改用下面的命令。安装器在缺少配置时初始化中国镜像。确需替换现有配置时，先备份再加 `--force-config`。

```sh
(
  installer=$(mktemp "${TMPDIR:-/tmp}/taffish-install.XXXXXXXX") || exit 1
  trap 'rm -f "$installer"' EXIT
  curl -fsSL -o "$installer" https://gitee.com/taffish-org/taffish/raw/v0.13.0/install/install-taffish.gitee.sh &&
    sh "$installer" --user --version 0.13.0
)
```

**仅对 0.11.0：** 在 Apple 芯片的 Mac 上，如果未登录 Gitee 时下载单个二进制文件遇到
HTTP 403，可将 [v0.11.0 标签归档](https://gitee.com/taffish-org/taffish/repository/archive/v0.11.0.tar.gz)
保存为 `taffish-v0.11.0.tar.gz`，并将[同一标签的安装器](https://gitee.com/taffish-org/taffish/raw/v0.11.0/install/install-taffish.gitee.sh)
下载到同一目录。确认本机有 GPG 后执行：

```sh
sh install-taffish.gitee.sh --user --archive taffish-v0.11.0.tar.gz --verify gpg
```

完成用户级安装后，回到[设置命令路径](#设置命令路径)继续。

<a id="安装本地-0120-候选"></a>

### 本地与离线安装

0.13.0 两个平台包均内置 Han Lisp 0.5.1 和所需运行时，无需另装 Lisp 或编译器。

| 平台 | 完整平台包 | 解包工具 |
| --- | --- | --- |
| Apple Silicon，macOS 15 或更新版本 | `taffish-0.13.0-darwin-arm64.tar.xz` | 系统 `/usr/bin/tar` |
| x86-64 Linux，glibc 2.17+，另核对内核能力 | `taffish-0.13.0-linux-amd64.tar.gz` | `tar` 和 `gzip` |

macOS 包不再需要 Homebrew 或 `zstd`。但从 0.11.0 升级时，请保留旧 `zstd` 直到
升级完成：若没有旧收据，安装器可能需要运行旧命令来核实身份。Mac 上浏览器下载的包即使验签通过也可能被系统拦截。离线部署可在可信联网主机用 `curl` 下载，再传入目标机。

通过可信渠道取得匹配的 0.13.0 安装器和完整平台包。把 `install-taffish.sh`、平台包、
`ARCHIVE-SHA256SUMS`、`ARCHIVE-SHA256SUMS.asc` 和 `TAFFISH-RELEASE-KEY.asc`
放在同一目录。确认 `gpg` 和 `gpgv` 可用后，在该目录运行：

```sh
sh install-taffish.sh --local --version 0.13.0 --user --verify gpg
```

`--local` 从本地选择匹配的平台包，不下载载荷，也跳过安装后的索引更新。
`--verify gpg` 要求归档清单和程序清单的签名均有效，并分别在解包和安装程序前核对摘要；
它不认证安装脚本本身。安装后设置 `PATH`，需要获取 Hub 索引时再主动运行 `taf update --user`。

若要先查看许可文本，在上面的安装命令末尾加 `--show-runtime-license`。安装器会校验文件并显示条款，随后退出，不安装程序。旧 Linux 包可能需要显式确认，详见[管理员说明](system-administration.cn.md#本地安装与运行时条款)。

Gitee 在线安装器自动按顺序合并 macOS 分片，再校验整包。缺片即停止，不切换到 GitHub。GitHub 和 Linux 使用整包。`--local` 不能直接读取 `.parts`，请先按清单校验分片并依序合并。若整包已改名，在 `--local` 后加 `--archive /path/to/file`，校验文件仍与包相邻。

安装完成后回到[设置命令路径](#设置命令路径)。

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

## 查找 app

搜索：

```sh
taf search augustus
taf search blast
```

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

`taf info` 和普通索引安装 `taf install` 支持只写上游版本。按原文精确匹配，预发布版也可指定，修订号按数字比较（`r10` 高于 `r2`）。没有匹配就报错。给本地查询、修复、卸载、依赖和 MCP 指定版本时，请写完整 ID。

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

1. 升到 0.13.0 或回退前，先停止对每份共用历史文件的所有写入。`taf history --path` 只显示默认文件，另查各封装的 `TAF_HISTORY_FILE`。备份历史文件，检查在原路径后追加 `.lock` 得到的锁文件（如 `history.jsonl.lock`）。名称含方括号或反斜杠时，如有转义副本也要保留。超时不要直接删锁。
2. 若 0.12.0 个人数据目录的 `bin` 链接指向目录外，在数据目录内新建独立目录，避开受管子目录。只复制 `<home>/apps/<package>/<version-id>/install.json` 列出的版本启动器和默认启动器中的普通文件，保留执行权限。改指新目录后，通过链接测试两类命令，再决定如何处理原件。
3. 使用目标版本的[安装器](#install)，沿用原范围和路径。加 `--dry-run` 预览，确认后去掉该选项执行。离线升级用 `--local --verify gpg`。核对三个命令的路径、版本和[收据摘要](troubleshooting.cn.md#receipt)。
4. 用 0.13.0 安装器升级时，每次重新指定需要的 `--skill-links` 模式；如需保留先前的禁用选择，省略所有 Skill 选项。刷新[随包 Skill](agent-skill.cn.md)，重连各 MCP 客户端，核实实际加载的副本和模式。回退到旧版时不要给旧安装器传 Skill 选项；既有链接仍可能启动旧服务。

## 维护已安装 app

`taf update` 和 `taf upgrade` 都不升级核心或 Skill。先运行 `taf update`，用 `taf outdated --json` 分别查看软件和[参数资料](app-interfaces.cn.md)。只更新资料时，用 `taf upgrade --interfaces APP VERSION-ID` 预览单个完整版本，或用 `taf upgrade --interfaces --all-installed` 预览所有已安装版本。确认后加 `--yes`。没有资料不代表 App 无法运行。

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
高于这个环境变量。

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

GitHub 安装器默认跳过配置初始化。Gitee 安装器默认尝试创建 `china` 配置，已有文件时不会自动覆盖。只有上述路径还没有文件且需要写入 GitHub 配置时，才运行下面的命令。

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
