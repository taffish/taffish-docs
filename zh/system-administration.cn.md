# TAFFISH 系统管理员指南

[English](../en/system-administration.en.md) | [中文](system-administration.cn.md)

**适用于 TAFFISH 0.13.2。** 先用 `taf --version` 核对版本。旧版指南见 [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/system-administration.cn.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/system-administration.cn.md) 及 [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0)。

这份指南面向在共享工作站、服务器或 HPC 登录节点上安装 TAFFISH 的系统管理员。它覆盖
system scope、权限、全局 shell 集成、容器后端，以及集中管理 app 与用户个人状态之间的边界。

TAFFISH 不是调度器。系统级安装的 `taf-*` 命令可以从普通 shell、Slurm/PBS/LSF
脚本、workflow system、Python、R 或 AI 客户端调用；任务调度和资源策略仍由外层平台负责。

## 目录

- [Scope 模型](#scope-模型)
- [默认布局](#默认布局)
- [系统级安装 TAFFISH](#系统级安装-taffish)
  - [本地安装与运行时条款](#本地安装与运行时条款)
- [初始化受管安装](#初始化受管安装)
- [支持 Scope 的命令矩阵](#支持-scope-的命令矩阵)
- [配置与镜像](#配置与镜像)
- [系统与用户混合部署](#系统与用户混合部署)
- [命令路径](#命令路径)
- [系统级 Shell 补全](#系统级-shell-补全)
- [系统级 Vim 与 Neovim](#系统级-vim-与-neovim)
- [容器后端策略](#容器后端策略)
- [共享系统上的 Apptainer](#共享系统上的-apptainer)
- [升级 TAFFISH 与 Apps](#升级-taffish-与-apps)
- [备份与移除](#备份与移除)
- [运维检查清单](#运维检查清单)

## Scope 模型

TAFFISH 支持两个相互独立的状态 scope：

| Scope | 用途 | 默认 home |
| --- | --- | --- |
| `--user` / `-u` | 单个用户拥有的状态和 app | `~/.local/share/taffish` |
| `--system` / `-s` | 由管理员为整台机器维护的共享状态和 app | `/opt/taffish` |

把 `taf` 二进制安装到系统目录，不会改变后续命令的默认 scope。所有支持 scope 的命令
每次调用时仍默认使用 user scope。不带 `--system` 的 `taf update` 更新的是当前调用账号
的用户级 index，而不是共享 index；只有以 root 身份运行时，才会更新 root 的用户级 index。

管理员脚本、runbook 和示例都应显式写出 scope。

## 默认布局

| 项目 | User Scope | System Scope |
| --- | --- | --- |
| 核心命令 | `~/.local/bin` | `/usr/local/bin` |
| 已安装 app 命令 | `~/.local/share/taffish/bin` | `/usr/local/bin` |
| TAFFISH home | `~/.local/share/taffish` | `/opt/taffish` |
| 配置文件 | `~/.local/share/taffish/config.toml` | `/opt/taffish/config.toml` |
| 缓存 index | `<home>/index/current.json` | `<home>/index/current.json` |
| 已安装 app 源码与元数据 | `<home>/apps` | `<home>/apps` |
| Apptainer SIF 缓存 | `<home>/images/sif` | `<home>/images/sif` |

自定义部署可设置 `TAFFISH_SYSTEM_HOME` 和 `TAFFISH_SYSTEM_BIN_DIR`。管理员和普通用户应使用相同的值。用 `taf config path --system` 核对共享配置路径，安装 App 后再用 `taf which --system APP` 核对启动器路径。

## 系统级安装 TAFFISH

按[快速开始](quick-start.cn.md#install)选择 GitHub 或 Gitee。只从 `v0.13.2` 标签下载安装脚本，独立核对来源后，统一保存为 `install-taffish.sh`，供下方命令使用。已有平台包见[本地安装](#本地安装与运行时条款)。升级请先看[迁移检查](quick-start.cn.md#migration)。

在受管目录中预览。`--dry-run` 不下载或写入，也不证明验签成功。

```sh
sh install-taffish.sh --system --version 0.13.2 --verify gpg --dry-run
```

确认范围、路径和链接计划后，管理员可运行 `sudo sh install-taffish.sh --system --version 0.13.2 --verify gpg`。Linux 请先阅读下节条款。自定义路径用 `--prefix DIR` 时，核心命令位于 `DIR/bin`，数据位于 `DIR/share/taffish`，后续调用也要设置前述两个系统变量。含中文等非 ASCII 字符的路径请用 UTF-8 环境并核对 `taf config path --system`。

对 0.11.0，如果在 Apple 芯片的 Mac 上从 Gitee 下载二进制时遇到 HTTP 403，可按[快速开始](quick-start.cn.md#其他安装方式)使用正式标签归档安装。
共享安装请以 root 身份运行安装器，把示例的 `--user` 换成 `--system`，保留 `--verify gpg`。

默认系统安装把三个核心命令写入 `/usr/local/bin`，创建共享数据目录并复制补全和 Vim 文件。系统安装保留全局和个人 Shell 启动文件。请在登录节点及实际作业环境中确认命令路径。

GitHub 入口默认沿用内置设置或已有配置。Gitee 入口只在缺少配置时创建 `china` 配置。升级或切换下载站点时，原配置默认保留。在原目录和范围内用 `taf config --system` 及 `taf config path --system` 复核。

**自动部署应同时检查退出码和[安装后汇总](troubleshooting.cn.md#post-install)。** 非零退出时停止后续部署。即使核心安装返回 0，目录初始化、配置检查或索引更新仍可能出现 `warning`。若只有 `update=warning`，网络恢复后运行 `sudo taf update --system` 即可。使用 `--local` 或 `--no-update` 时，`update=skipped` 符合预期。安装时加 `--verbose` 可保留详细输出。

标准路径默认在系统共享目录为[随包 Skill](agent-skill.cn.md)创建链接，不写各用户的个人目录或 MCP 配置。自定义路径默认只安装受管副本。`--skill-links none` 仅本次不新建链接，`--no-skill` 会记住跳过安装或更新的选择；已有链接均保留。请把链接策略用于预览和实际安装两步。

<a id="本地-0120-候选与运行时条款"></a>

### 本地安装与运行时条款

按[快速开始](quick-start.cn.md#本地与离线安装)准备匹配的 0.13.2 安装器、
完整平台包和校验文件。两个官方平台包都无需用户另装 Lisp。[x86-64 Linux](troubleshooting.cn.md#linux-runtime) 需 glibc 2.17+、相应内核能力、`tar` 和 `gzip`；
Apple Silicon 需要 macOS 15 或更新版本，使用系统 `tar`。macOS 从 0.11.0 升级时，
请保留旧 Homebrew `zstd` 直到旧命令替换完成。

确认 `gpg` 和 `gpgv` 可用后，先阅读经校验的平台包内的运行时条款。下方命令不会
安装或执行包内程序：

```sh
sh install-taffish.sh --local --version 0.13.2 --verify gpg --show-runtime-license
```

Linux 用户无需另购或安装 LispWorks。共享部署前，请安排使用者阅读并接受随包条款。管理员只有获得授权后才能代为接受。**先看上面命令输出的 Agreement ID**，同一个 TAFFISH 版本也可能有不同的条款。

| Linux 平台包中的条款 | 安装、重装或升级时的行为 |
| --- | --- |
| `TAFFISH-LW-RUNTIME-2`（0.13.0、0.13.1、0.13.2） | 安装器显示告知后继续，不读取终端输入。安装或使用即表示接受。不同意时请勿安装或使用。已有脚本可保留 `--accept-runtime-license`。 |
| `TAFFISH-LW-RUNTIME-1`（含 0.12.0）或无法识别的条款 | 需要在控制终端输入 `yes`。若没有控制终端，只有在读过条款且有权接受时才可显式传入 `--accept-runtime-license`，否则安装停止。 |

已核实为第 2 版条款且同意后，管理员可用同一组文件进行离线安装。

```sh
sudo sh install-taffish.sh --local --version 0.13.2 --system --verify gpg
```

两个平台均将许可文件安装到 `<TAFFISH_HOME>/share/licenses/`。Linux 安装收据记录条款文件、摘要和 `runtime_license_acceptance`。`installation` 表示随安装接受，`flag` 表示使用了显式选项，`terminal` 表示在终端输入了 `yes`。macOS 可查看 SBCL 声明，无需确认 Linux 运行时条款。

新建共享目录通常为 `0755`，已有目录保留原权限。即使安装成功，也请切换至普通账户，检查能否逐级访问、执行三个命令和读取共享 App 与所需链接。

`--local` 跳过在线索引更新。允许联网后，再主动运行 `sudo taf update --system` 刷新共享索引。

## 初始化受管安装

检查手动安装或未完成的部署时，先查看共享目录和配置路径。

```sh
taf doctor --system
taf config path --system
```

只有缺少共享目录时才用 `sudo taf doctor --init --system` 补建。配置文件不存在且需要显式指定镜像源时，选用 `sudo taf config init --system --github` 或 `sudo taf config init --system --china`。已有配置请跳过初始化。联网后可用 `sudo taf update --system` 刷新索引，再以普通用户运行 `taf doctor --system`。

仅当管理员决定用中国镜像模板替换现有共享配置时，才使用下面的 `--force`。先核对并备份上一步显示的文件。

```sh
sudo taf config init --system --china --force
sudo taf update --system
```

使用默认路径安装并检查一个共享 App。系统已安装该版本时，跳过安装行。`--system` 选择查询范围，不能改变 shell 的命令查找顺序。若也安装了个人版，请对照 `taf which` 报告的启动器路径，用共享命令和编译器的绝对路径验证。自定义安装请替换下方路径。最后一行由具备容器权限的普通用户运行。若使用 Apptainer，请该用户先执行 `taf doctor --init --user` 准备个人缓存。

```sh
taf search --system fastqc
sudo taf install --system fastqc 0.12.1-r1
taf list --system
taf which --system fastqc 0.12.1-r1
TAFFISH=/usr/local/bin/taffish /usr/local/bin/taf-fastqc-v0.12.1-r1 -- --version
```

## 支持 Scope 的命令矩阵

| 命令 | 典型系统用法 | 是否写入系统状态 |
| --- | --- | --- |
| `taf update` | `sudo taf update --system` | 是 |
| `taf search` | `taf search --system <QUERY>` | 否 |
| `taf info` | `taf info --system <APP>` | 否 |
| `taf install` | `sudo taf install --system <APP>` | 是，dry-run 除外 |
| `taf outdated` | `taf outdated --system` | 否 |
| `taf upgrade` | `sudo taf upgrade --system --yes` | 应用计划时写入 |
| `taf upgrade --interfaces` | `taf upgrade --interfaces --all-installed --system` | 预览只读，确认后加 `--yes` 写入 |
| `taf prune` | `sudo taf prune --system --yes` | 应用计划时写入 |
| `taf uninstall` | `sudo taf uninstall --system <APP>` | 是，dry-run 除外 |
| `taf list` | `taf list --system` | 否 |
| `taf which` | `taf which --system <COMMAND>` | 否 |
| `taf doctor` | `taf doctor --system` | 仅 `--init` 写入 |
| `taf config` | `taf config --system` | `init` 或带值的 `language <LANGUAGE>` 写入；查看命令只读 |

`taf new`、`taf check`、`taf run`、`taf build` 和 `taf publish` 等项目命令
不是系统 package 管理命令。

## 配置与镜像

user scope 按以下顺序加载配置：

1. system config；
2. user config；
3. `TAFFISH_CONFIG` 指定的显式文件。

后加载的文件覆盖前面的配置。因此管理员可以给出站点默认值，并在本地策略允许时让用户覆盖。
system scope 读取 system config 和可选显式配置，但不读取 user config。

诊断共享机器时应分别检查：

```sh
taf config --system
taf config path --system
taf config --user
taf config path --user
```

`taf config language --system` 只显示语言设置。保存系统语言可用
`sudo taf config language en --system`（或 `zh`）；此操作需要 root 权限。

source rewrite 只改变 app 仓库 clone URL，不会重写容器 registry URL。私有或地区化部署
仍需单独保证目标容器镜像可以访问。

## 系统与用户混合部署

一种常见部署方式是只把三个核心命令安装到系统范围，让每位研究者在 user scope 中维护
个人 app 和 index：

```sh
export PATH="$HOME/.local/share/taffish/bin:/usr/local/bin:$PATH"
command -v taf
command -v taffish
command -v taffish-mcp
```

三个核心命令都应指向 `/usr/local/bin`，检查无误后再初始化个人环境。不要让 `~/.local/bin` 下的旧核心抢先匹配。

```sh
taf doctor --init --user
taf update --user
taf install --user fastqc
```

用户也可以直接运行 `/usr/local/bin` 中集中安装的 app。要检查系统安装元数据，必须使用
`taf list --system` 或 `taf which --system`；默认 `taf list` 只读取个人 user home。

## 命令路径

系统 App 启动器和三个核心命令默认共用 `/usr/local/bin`。请确认该目录在使用者的 `PATH` 中。

用户级安装则有意分开：

```text
~/.local/bin                    # taf, taffish, taffish-mcp
~/.local/share/taffish/bin     # 已安装的 taf-* 命令
```

`taf doctor --user` 和 `taf doctor --system` 检查当前范围的 App 命令目录是否在 `PATH` 中。若多个版本共存，用目标核心命令的完整路径运行 `/usr/local/bin/taf doctor --system --json`，检查是否出现 [`core_command_path` 警告](troubleshooting.cn.md#path)。

## 系统级 Shell 补全

安装后的 completion 文件位于 `/opt/taffish/share/completions`。

使用 `bash-completion` 的 Bash：

```sh
sudo install -m 0644 /opt/taffish/share/completions/bash/taf /etc/bash_completion.d/taf
sudo install -m 0644 /opt/taffish/share/completions/bash/taffish /etc/bash_completion.d/taffish
```

也可以在全局交互式 Bash 启动文件中加入：

```sh
source /opt/taffish/share/completions/bash/taf
source /opt/taffish/share/completions/bash/taffish
```

Debian 系通常使用 `/etc/bash.bashrc`，Red Hat 系通常使用 `/etc/bashrc`。

Zsh 应在站点 `compinit` 之前把安装目录加入全局 `fpath`：

```zsh
fpath=(/opt/taffish/share/completions/zsh $fpath)
autoload -Uz compinit
compinit
```

Fish 可以把两个 `.fish` 文件复制到 `/usr/share/fish/vendor_completions.d` 或
`/usr/local/share/fish/vendor_completions.d` 等 vendor completion 目录。Shell 包布局
会随系统变化，选择全局路径前应先检查目标机器。

## 系统级 Vim 与 Neovim

安装后的 Vim 文件位于 `/opt/taffish/share/vim`。可以在全局 Vim 配置中加入：

```vim
set runtimepath+=/opt/taffish/share/vim
```

也可以把 `syntax/taf.vim` 和 `ftdetect/taf.vim` 复制到站点 Vim runtime。常见位置包括
`/usr/share/vim/vimfiles`、`/usr/local/share/vim/vimfiles` 和 `/etc/xdg/nvim`，
但准确路径取决于操作系统。

## 容器后端策略

TAFFISH 可以自动选择可用后端，也可以接收显式 backend override。站点应明确记录支持哪种后端：

- Docker 使用 daemon 和站点级 socket 权限；Docker group 成员资格具有安全敏感性。
- Podman 常按用户使用并支持 rootless；不同用户的 image store 可能不共享。
- Apptainer 通常最适合没有普通用户 Docker daemon 权限的 HPC 和共享 Linux 系统。

机器专用 runtime 参数应放在 `TAFFISH_DOCKER_RUN_ARGS`、`TAFFISH_PODMAN_RUN_ARGS`
和 `TAFFISH_APPTAINER_RUN_ARGS` 等环境变量中。调度器指令和资源申请仍由外层 job script
或 workflow system 管理。

## 共享系统上的 Apptainer

共享启动器和共享镜像是两件事。默认先查系统缓存，再查个人缓存；两处都没有同名 SIF 时，才按相同顺序查找写入位置。普通 CLI 还会[挂载调用者的家目录和当前工作目录](security-model.cn.md#容器运行边界)。不要用 `sudo` 运行 App 来预缓存镜像，`-- --help` 也会执行容器代码。

**个人缓存。** 保持系统缓存仅管理员可写。每个用户运行 `taf doctor --init --user` 补建个人目录。系统未提供的镜像可在首次运行时拉到个人缓存。

**管理员预缓存。** 以已安装的共享 FastQC 为例，在普通账户下只打印生成的脚本：

```sh
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH=/usr/local/bin/taffish /usr/local/bin/taf-fastqc-v0.12.1-r1 --compile --version
```

按脚本中的 `taffish_pull_ref` 和 `taffish_sif_name` 核对镜像来源和预期文件名。用普通账户在私有目录中单独执行 `apptainer pull`，按站点策略核验镜像，再由管理员按预期文件名放入 `${TAFFISH_SYSTEM_HOME:-/opt/taffish}/images/sif`，供用户只读。不要以管理员身份执行生成的脚本。

**共享可写缓存。** 系统安装器默认以 `0755` 新建 SIF 目录，已有目录保留原权限。只有信任所有能写入缓存的用户时，才考虑显式指定 `--shared-sif-cache`。它只把 SIF 目录设为 `1777`。粘滞位不能阻止他人抢先创建同名镜像。用 `taf doctor --system` 查看缓存策略，不会修改权限。

## 升级 TAFFISH 与 Apps

**核心和 Skill。** 先按[升级与回退](quick-start.cn.md#migration)协调暂停历史写入，核对用户启动器和安装收据。用站点批准的新版安装器，沿用 `--system`、原路径和 Skill 策略。升级后以普通用户复核路径和实际运行。重新连接 MCP，分别核实身份与模式。

**共享 App。** 在同一范围刷新索引，分别预览软件和[参数资料](app-interfaces.cn.md)：

```sh
sudo taf update --system
taf outdated --system --json
taf upgrade --system
taf upgrade --interfaces --all-installed --system
```

确认后，软件升级用 `sudo taf upgrade --system --yes`，仅更新资料用 `sudo taf upgrade --interfaces --all-installed --system --yes`。要限定单版，请把 `--all-installed` 替换成 [`APP SELECTOR`](quick-start.cn.md#pin)。

**清理单独决策。** 升级后重新运行 `taf prune --system` 预览，先查 Flow 或作业固定的旧版本。清理不会自动检查这些依赖；确认可删后再用 `sudo taf prune --system --yes`。

`upgrade --prune-old`、`prune` 和 `uninstall` 会删除 TAFFISH app 源码、元数据和 launcher，
但不会删除 Docker、Podman、Apptainer 或 SIF 镜像缓存。

## 备份与移除

修改 system home 前，应备份自定义 `/opt/taffish/config.toml` 和需要保留的本地 app、
index 数据。TAFFISH 当前没有专用核心卸载器。

移除核心前：

1. 使用 `--system` 列出并按需卸载集中管理的 app。
2. 保留站点策略要求的配置、日志或缓存。用 `readlink` 逐一核对 Skill 链接，只断开确实指向本次安装的链接。
3. 移除 `/usr/local/bin/taf`、`/usr/local/bin/taffish` 和
   `/usr/local/bin/taffish-mcp`。
4. 只有确认没有需要保留的状态后，才移除 `/opt/taffish`。

不要在可能存在其他命令的机器上使用宽泛通配符删除 `/usr/local/bin/taf-*`。应通过
`taf list --system`、`taf which --system` 和 install metadata 识别 TAFFISH 管理的 launcher。

## 运维检查清单

- [ ] 普通用户能运行三个核心命令；路径、版本和收据一致，所需的 Skill 链接可读。
- [ ] `taf doctor --system` 显示预期的 home 和 command bin。
- [ ] `taf config --system` 显示预期的 index 与镜像策略。
- [ ] `taf search --system <QUERY>` 可以读取系统 index。
- [ ] 可以使用 `sudo taf install --system APP` 安装测试 app。
- [ ] 普通用户的 `PATH` 可以找到 app 命令。
- [ ] 普通用户可以使用站点选择的容器后端。
- [ ] Apptainer 缓存所有权遵循明确的站点策略。
- [ ] 只为站点实际支持的 Bash/Zsh/Fish 启用补全。
- [ ] Vim/Neovim 集成安装在站点策略规定的位置。
- [ ] 核心升级和 app 升级的责任已经分开记录。
- [ ] 已为当前机器记录备份和移除路径。

普通用户工作流见 [TAFFISH 快速开始](quick-start.cn.md)，运行故障见
[TAFFISH 故障排查](troubleshooting.cn.md)。
