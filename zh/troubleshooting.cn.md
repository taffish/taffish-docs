# TAFFISH 故障排查

[English](../en/troubleshooting.en.md) | [中文](troubleshooting.cn.md)

**适用于 TAFFISH 0.13.2。** 先用 `taf --version` 核对版本。旧版指南见 [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/zh/troubleshooting.cn.md)、[0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/troubleshooting.cn.md) 及 [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0)。

先定位失败的步骤。安装结束有警告时，先看[安装后汇总](#post-install)。已安装但命令找不到时，核对[路径和范围](#path)。

## 目录

- [安装后出现警告](#post-install)
- [找不到 `taf` 或已安装的 App 命令](#找不到-taf-或已安装的-app-命令)
- [升级后脚本仍有旧行为，或路径被展开](#old-output)
- [构建后 Flow 的 `taffish.toml` 被改写或截断](#flow-manifest)
- [系统级安装看起来是空的](#系统级安装看起来是空的)
- [安装器拒绝替换或 Skill 未更新](#receipt)
- [Linux 上能显示版本却不能查询](#linux-runtime)
- [macOS 上 `taffish` 找不到运行库](#macos-上-taffish-找不到运行库)
- [`taf update` 失败](#taf-update-失败)
- [App 能运行但没有参数资料](#app-help)
- [`taf install` 找不到 app](#taf-install-找不到-app)
- [诊断或修复已有安装](#诊断或修复已有安装)
- [GitHub 认证或发布失败](#github-认证或发布失败)
- [GHCR 镜像拉取失败](#ghcr-镜像拉取失败)
- [`taf run` 读不到标准输入或输出缺失](#run-streams)
- [Docker permission denied](#docker-permission-denied)
- [Podman machine 或 crun 报错](#podman-machine-或-crun-报错)
- [Apptainer 缺少 `mksquashfs`](#apptainer-缺少-mksquashfs)
- [Apptainer 提示 `no writable apptainer image directory found`](#apptainer-提示-no-writable-apptainer-image-directory-found)
- [构建镜像时 backend 不接受 Apptainer](#构建镜像时-backend-不接受-apptainer)
- [`taf check` 拒绝 `[smoke]`](#taf-check-拒绝-smoke)
- [smoke 命令因为嵌套引号失败](#smoke-命令因为嵌套引号失败)
- [参数被 wrapper 处理而不是传给上游工具](#参数被-wrapper-处理而不是传给上游工具)
- [`exec`: executable file not found](#exec-executable-file-not-found)
- [镜像里有工具但运行时找不到](#镜像里有工具但运行时找不到)
- [镜像存在于一个后端但另一个后端找不到](#镜像存在于一个后端但另一个后端找不到)
- [获取更多上下文](#获取更多上下文)

<a id="post-install"></a>

## 安装后出现警告

先检查安装器退出状态。若返回非零，请停在报错步骤，核对[安装收据和 Skill](#receipt)。看到 `TAFFISH 0.13.2 installed` 且退出码为 0 后，再看安装后各项的汇总。下面是只需重试索引更新的例子。

```text
post-install: doctor=ok config=skipped update=warning
```

在这个例子中，核心已装好，目录初始化成功，未重新创建配置，索引更新失败。只需恢复网络，在原数据目录和安装范围内重试索引更新。各项独立报告 `ok`、`skipped` 或 `warning`。

| 看到的状态 | 接下来做什么 |
| --- | --- |
| `update=warning` | 核对索引来源和网络，再运行 `taf update --user`。共享安装请管理员用 `sudo taf update --system`。详见[索引更新](#taf-update-失败)。 |
| `update=skipped` | `--local` 与 `--no-update` 会跳过刷新。需要索引时再联网更新。 |
| `config=skipped` | 可能保留了已有配置，也可能未要求初始化。用 `taf config --user` 查实际生效的设置。 |
| `config=warning` | 用 `taf config path --user` 和 `taf config --user` 检查文件类型、权限与内容，先保留原件。 |
| `doctor=warning` | 运行 `taf doctor --user` 查看目录与权限，缺少目录时用 `taf doctor --init --user` 补建。 |

以上个人命令用于系统安装时改用 `--system`，写入共享目录需相应权限。再次运行安装器时，可加 `--dry-run` 预览选择的范围和路径，加 `--verbose` 查看实际安装的校验和后续命令输出。

<a id="path"></a>

## 找不到 `taf` 或已安装的 App 命令

先打开新终端。标准个人安装会根据 `$SHELL` 按需添加核心命令和 App 目录。若仍找不到且采用默认个人安装路径，请在当前终端试下面一行。

```sh
export PATH="$HOME/.local/bin:$HOME/.local/share/taffish/bin:$PATH"
```

此设置只影响当前 Shell 和子进程。若要持久生效，先检查启动文件中是否已有 `TAFFISH PATH` 段落，避免重复添加。

- Zsh 检查 `~/.zshrc`。使用自定义 `ZDOTDIR` 时请手动设置。
- Bash 检查 `~/.bashrc` 及登录配置。安装器按 `~/.bash_profile`、`~/.bash_login`、`~/.profile` 的顺序取首个已有文件。都没有时，macOS 选第一个，Linux 选最后一个。
- 标准输出未连接终端或 `CI` 非空时，默认跳过自动设置。系统或自定义安装、未知 Shell、启动文件为符号链接时，请按提示手动设置。
- `--no-modify-path` 在同一数据目录记住选择，保留已有设置。给标准个人安装器加 `--modify-path` 可重新允许修改。

检查三个路径是否符合预期，确认来源后再核对版本。

```sh
command -v taf
command -v taffish
command -v taffish-mcp
taf --version
taffish --version
taffish-mcp --version
```

如果仍选中其他版本，请用**目标** `taf` 的完整路径运行 `doctor`。默认个人安装可用下行。

```sh
"$HOME/.local/bin/taf" doctor --user --json
```

从 0.13.1 起，`core_command_path` 警告会列出与收据冲突的核心命令。在 `evidence.conflicts` 中比较 `expected` 和 `actual`，调整 `PATH` 顺序。旧收据没有 `bin_dir` 时可能无警告，仍要核对上面的路径。若 App 使用了旧编译器，还要检查 `TAFFISH` 环境变量。

如果自定义了 `TAFFISH_USER_HOME`，还要加入它的 `bin` 子目录。系统级安装默认把
核心命令和 app 命令都放在 `/usr/local/bin`；共享命令找不到时运行
`taf doctor --system` 检查。

<a id="old-output"></a>

## 升级后脚本仍有旧行为，或路径被展开

按[升级与回退](quick-start.cn.md#migration)一起更新 `taf`、`taffish` 和 `taffish-mcp`，再核对[实际路径](#path)。

- 标准启动器运行时通过 `TAFFISH` 或 `PATH` 选择编译器，使用新编译器即可保留。若改了项目源码或帮助，运行 `taf build` 更新快照。
- 以前用 `taf compile`、启动器 `--compile` 等导出的 shell 脚本不会自行更新。用新编译器按原参数重新生成，另存后比较自动挂载和拉取命令，再验证运行结果。
- 0.13.2 会为自动挂载的主目录、工作目录和容器工作目录加引号。手写 shell 中，`::*WORKDIR*::` 和 `::*LOADDIR*::` 展开为原生路径；未引用的 `sample[1]` 可能匹配 `sample1`。在生成的 shell 中检查引号。要引用 shell 运行时所在的目录，可用 `"$PWD"`。

<a id="flow-manifest"></a>

## 构建后 Flow 的 `taffish.toml` 被改写或截断

旧版 Linux/LispWorks 重写含非 ASCII 文本的清单时可能截断文件。若仍要用旧版重建，先备份。若已损坏，停止构建，保留现场并从可信的完整副本恢复，核对未提交的修改。升级不能找回丢失的内容。

用 0.13.2 核对主文件中的调用和[依赖声明](taffish-toml-spec.cn.md#dependencies)。命令和版本一致时，`taf build` 保留原文件；有变化时会用 UTF-8 原子替换清单，可能移除过期项及依赖节内注释。核对差异并重跑 `taf check`。

## 系统级安装看起来是空的

即使 `taf` 本身来自系统安装，支持 scope 的命令仍默认读取 user scope。应显式使用：

```sh
taf doctor --system
taf config --system
taf list --system
taf which --system APP_OR_COMMAND
taf search --system QUERY
```

系统写操作通常需要管理员权限：

```sh
sudo taf update --system
sudo taf install --system APP
```

完整 scope 与权限矩阵见 [TAFFISH 系统管理员指南](system-administration.cn.md)。

<a id="receipt"></a>

## 安装器拒绝替换或 Skill 未更新

安装器提示 `refusing to replace non-TAFFISH command` 时，即使版本号相同，也请先核实文件来源：

1. 对照上述三个路径和原安装范围。默认收据是 `~/.local/share/taffish/install-receipt.toml` 或 `/opt/taffish/install-receipt.toml`。先用 `ls -ld` 确认三个命令与收据是普通文件；发现链接先停下核实。
2. 核对 `scope`，用 `shasum -a 256` 或 `sha256sum` 计算三个程序的摘要，分别对照 `taf_sha256`、`taffish_sha256`、`taffish_mcp_sha256`。若三者均与同一已验签平台包内清单一致但收据不符，先按[升级准备](quick-start.cn.md#migration)停写，用该匹配包在原范围和路径 `--local --verify gpg` 重装，核对收据后再升级。无法确认来源时请保留原件，不要修改收据或强制覆盖。
3. 若暂存程序的 `--version` 自检失败，安装器尚未替换原命令和收据。若报错发生在部署 Skill 时，核心可能已安装成功。默认冲突可只告警；显式要求部署时失败会返回非零。检查[受管副本和实际链接](agent-skill.cn.md)，刷新客户端，逐一重连 MCP 并核实模式。

**只读核对示例。** 以下使用默认个人路径。系统安装请先把 `bin_dir` 改为 `/usr/local/bin`，把 `receipt` 改为 `/opt/taffish/install-receipt.toml`。自定义安装使用原路径。

```sh
bin_dir="$HOME/.local/bin"
receipt="$HOME/.local/share/taffish/install-receipt.toml"
ls -ld "$bin_dir/taf" "$bin_dir/taffish" "$bin_dir/taffish-mcp" "$receipt"
```

仅当四行均以 `-` 开头，表明四个文件都存在且是普通文件时，才在同一终端继续。将三个输出摘要按命令名与收据逐一对照。

```sh
grep -E '^(scope|version|bin_dir|taf_sha256|taffish_sha256|taffish_mcp_sha256) = ' "$receipt"
if command -v sha256sum >/dev/null 2>&1; then
  sha256sum "$bin_dir/taf" "$bin_dir/taffish" "$bin_dir/taffish-mcp"
else
  shasum -a 256 "$bin_dir/taf" "$bin_dir/taffish" "$bin_dir/taffish-mcp"
fi
```

<a id="linux-runtime"></a>

## Linux 上能显示版本却不能查询

0.13.2 的 x86-64 Linux 包内置 Han Lisp 0.5.1 的进程启动模块，不用另装 C 编译器。除 glibc 2.17+ 外，获取安全随机字节需要 `getrandom`；受监督或后台进程还需要支持文件封印的 `memfd_create`、可访问的 `/proc/self/fd` 和加载内嵌模块的权限。内核版本号不足以判断这些能力。

用实际账户做一次所需查询或调用预览。含中文等非 ASCII 字符的路径请使用 UTF-8 环境并核对 `taf config path --user`。在精简镜像中，若 `mktemp` 链接到 BusyBox 导致 `taf run` 创建临时目录失败，可改用独立的 GNU Coreutils 命令。

## macOS 上 `taffish` 找不到运行库

0.12.0、0.13.0 至 0.13.2 的 Apple Silicon 程序仅链接 macOS 系统库，最低版本为 macOS 15。若提示找不到 `libzstd`，先用 `command -v` 核实是否选中了旧命令或自建程序。

已发布的 0.11.0 Apple Silicon 程序依赖 Homebrew `zstd`。升级完成前请保留它；缺少旧收据时安装器可能需要运行原命令来识别身份。仅针对 0.11.0 可运行：

```sh
brew install zstd
```

然后重新检查：

```sh
taffish --version
taffish-mcp --version
taf doctor
```

安装这个库不代表支持更早的 macOS。如果浏览器下载的包验签通过却提示 `candidate smoke test failed: taf --version`，请检查系统拦截提示。单凭该错误无法断定原因；GPG 也不等于 Apple 代码签名或公证。遵循站点策略，按[终端或离线步骤](quick-start.cn.md#install)准备同版文件。

## `taf update` 失败

主索引失败时 `taf update` 退出 1，保留旧索引。若只是可选参数库清单核验失败，CLI 会告警，主索引更新成功仍退出 0。先核对报错对象、站点和范围，再检查网络。

可以尝试：

```sh
taf update
taf update --url INDEX_URL
```

需长期切换到镜像时，先检查并备份配置；`--force` 会替换已有配置：

```sh
taf config --user
taf config path --user
taf config init --user --china --force
taf update --user
```

生成的中国镜像 profile 会改变 index URL，并在 `taf install` clone app 仓库时把
canonical GitHub 仓库 URL 重写为配置的镜像地址。如果使用内部 Git 服务，可以直接
编辑 `config.toml`，把 `[index].url` 和 `[[source.rewrite]].to` 指向内部镜像。

如果你的网络需要代理，需要在 TAFFISH 外部配置 shell、Git 或系统代理。

镜像配置不会自动镜像容器 registry。如果某个 app 使用 GHCR，运行 app 的机器仍然
需要能访问这个镜像来源。

<a id="app-help"></a>

## App 能运行但没有参数资料

安装成功不保证有说明。先用同一范围的 `taf update` 刷新索引。以已安装的 AGAT 为例，依次看索引推荐、本地启用资料、两者差异和更新预览：

```sh
taf info agat 1.7.0-r1 --json
taf which agat 1.7.0-r1 --json
taf outdated --json
taf upgrade --interfaces agat 1.7.0-r1
```

系统安装每一步都加 `--system`。索引明确没有推荐时，不要靠重装补资料。若提示来源或摘要有误，请保留原件并核对索引来源。普通重复安装不会刷新资料；核对计划后才给最后一条加 `--yes`。详见[参数资料指南](app-interfaces.cn.md)。

若 0.13.0 的 `taf which` 或 `taf doctor` 无法读取带小数的有效参数描述（如部分 BEDTools、BEDOPS 版本），先用 0.13.1 或更高版本重查同一安装。仍报错时再检查实际来源和摘要。

## `taf install` 找不到 app

先更新本地 index：

```sh
taf update
```

然后搜索：

```sh
taf search KEYWORD
taf list --online
```

搜索会匹配推荐版本的关键词和分类。若只知道旧版本，请用包名查询 `taf info`，再[固定正确的版本](quick-start.cn.md#pin)。找不到命令时先核对是否选对 `--user` 或 `--system`。

如果某个仓库刚发布，需要等待 `taffish-index` 自动化运行；如果你是 index
维护者，也可以手动触发 index 自动化。

先用 `taf info augustus` 查看默认推荐。若没有推荐，用 `taf list --online --json` 查看该包的 `versions`，从中选择完整 ID。仅写上游版本时按原文精确匹配，不支持范围或模糊匹配。

如果完整 `version_id` 本身以小写 `v` 开头（如 `v0.1.0-r1`），将它作为独立版本参数时用 `vv0.1.0-r1`。解析器会去掉一个标签前缀。仅传上游版本时仍写 `v0.1.0`。运行 `taf info APP vv0.1.0-r1 --compact --json`，确认 `version_id` 是 `v0.1.0-r1`，再复用返回的 `selector`。只指定 App 名时查到的是推荐版。

下列命令会实际安装，前两种写法需要默认推荐，后两种固定同一版本。任选一条，先在 `install` 后加 `--dry-run` 预览，确认后再执行。若 `taf list` 已列出所选版本，请跳过预览和安装：普通安装即使加了 `--dry-run` 也会拒绝已有版本。

```sh
taf install augustus
taf install taf-augustus
taf install augustus 3.5.0-r1
taf install taf-augustus-v3.5.0-r1
```

## 诊断或修复已有安装

先确认是哪个账号、范围和完整版本。例如，`taf which --user --json fastqc 0.12.1-r1` 查询当前账号。若命令失败，请看标准错误，不能假定有 JSON 输出。英文提示 `app version is not installed` 只说明该范围内未安装指定版本。

在 [MCP](taffish-mcp.cn.md) 中，`unavailable/not-installed` 表示本次查询的版本未安装。`unavailable/inspection-failed` 表示未能完成检查，先核对目录权限和收据，再决定是否修复。

先在**原安装范围**检查：

```sh
taf doctor index --user
taf doctor hub augustus --user --verbose
```

两者均离线只读；省略 app 名可检查所有本地安装，用 `--json` 可见完整详情。共享安装
使用 `--system`。旧安装缺少构建清单可能只是 `unverified`，不等于已损坏。先看问题
对应的路径：命令快捷入口损坏不等于版本化 wrapper 损坏。修复前备份有意的本地修改。

按精确版本预览（请换为实际安装的版本），或选择批量范围：

```sh
taf install augustus 3.5.0-r1 --repair --user --dry-run
taf install --all --repair --user
taf install --all-installed --repair --user
```

点名精确版本时，**去掉 `--dry-run` 即执行**。两个批量命令则默认预览，加 `--yes`
才执行：`--all` 只选择已安装的 index 推荐版本；`--all-installed` 包括已安装的历史
版本。均不补装缺失版本或依赖、不升级、不清理，已验证的 App 本体跳过重建，但仍可补齐或更新参数资料。任一受阻目标都会阻止
整批开始写入；私有或未知来源、自定义命令入口和不安全路径不覆盖。重建需要身份匹配且
commit 已固定。修复不能与 `--force`、`--from` 或 `--prune-old` 组合。
操作中断时请保留日志和备份以供恢复检查，不要删除它们来强制重跑；
整批不是原子事务，后续失败不会撤销此前成功的修复。

## GitHub 认证或发布失败

`taf publish` 不会替你登录 GitHub。重试前，先检查本地 Git 仓库和 GitHub CLI 的登录状态：

```sh
git remote -v
git status
gh auth status
```

核对 `taffish.toml` 的 `[repository].url` 指向目标仓库，并确认当前账号有权访问。
认证失败不等于仓库不存在。

- **检查项目**：即使只预演或只发布标签，也需要与完整包装版本匹配的英文 `help-v1` 文件 `docs/interface.cwl`，且状态为 `ready`。嵌套项目的独立 Git 工作树应以 `taffish.toml` 所在目录为根。
- **首次发布前**：先选好[发布渠道](app-developer-guide.cn.md#发布)，用 `--dry-run` 预览拟采用的选项。
  如果 Git 需要在终端询问凭据，可加 `--prompt`。只有确认仓库不存在、而且打算创建公开仓库时，
  才加 `--create-repo --public`。不要用 `--yes` 测试登录。
- **如果 `release.md` 被拒绝**：使用 `--release` 时，首行用作发布提交的摘要，全文用作 GitHub Release 说明。
  从 0.8.1 起，首行不能是默认占位符 `TODO` 或 `TODO: release summary`；正常摘要中可以出现 `todo`。

<a id="publish-retry"></a>

**`taf publish --yes` 出错后能否改选项？** 先核对 Git 和 GitHub 上的提交、标签和 Release，再看本次使用的 TAFFISH 用户目录下的事务记录。下方第二行以 `example/my-tool`、标签 `v0.1.0-r1` 为例：

```text
${TAFFISH_USER_HOME:-$HOME/.local/share/taffish}/history/publish/<owner>--<repo>/<tag>.json
${TAFFISH_USER_HOME:-$HOME/.local/share/taffish}/history/publish/example--my-tool/v0.1.0-r1.json
```

- **新发布未通过首次仓库预检。** 0.13.2 在预检通过后、构建或修改本地 Git 仓库前才新建事务。预检失败可能留下失败历史事件，不等于已有事务。确认未建事务后可修正选项；例如确认仓库不存在且获准公开建仓时，补上 `--create-repo --public` 重新预演，确认后再执行。
- **已有事务，包括 0.13.1 留下的记录。** 预检失败会保留原记录。即使 `commit` 为空，也要保留原仓库、渠道、构建和建仓选项及 `release.md`。原来没加 `--create-repo` 时，先恢复访问权限，或经授权手动创建确实缺失的仓库，核对可见性和发布保护策略。去掉 `--yes` 预演，确认后按原命令续发，匹配的步骤会跳过。
- **提示同一发布正在进行。** 共用同一 TAFFISH 用户目录时，同仓库同标签的第二条并发 `--yes` 在读取事务前即报 `[publish:conflict]`。等第一条结束后核实结果。锁释放后 `.json.lock` 可能仍在，请保留。预演不加锁，不写事务或发布历史，也不预留渠道。

如果提交、标签或 Release 有冲突，请停止。不要删除事务记录以更改选项；记录损坏或缺失也不代表可以覆盖远端对象。

## GHCR 镜像拉取失败

app 可能安装成功，但运行时因为镜像无法拉取而失败。

0.13.2 生成的脚本将自动拉取输出送到 stderr。拉取失败时，脚本在运行容器的 `run` 或 `exec` 前退出：Docker 和 Podman 保留 `pull` 的退出码，Apptainer 返回 1。若数据中出现拉取进度，检查[旧脚本](#old-output)和 `2>&1` 等重定向。单独重试失败的命令，立即核对退出码；外层管道可能只报告最后一条命令的状态。

检查：

- `taffish.toml` 里的 image 名称；
- image tag 是否匹配 `<version>-r<release>`；
- GHCR package 是否 public；
- 运行 app 的机器是否能访问 `ghcr.io`。

手动测试：

```sh
docker pull ghcr.io/taffish/APP:VERSION-rRELEASE
podman pull ghcr.io/taffish/APP:VERSION-rRELEASE
```

<a id="run-streams"></a>

## `taf run` 读不到标准输入或输出缺失

从 0.13.2 起，`taf run` 按原始字节传递非终端 stdin、stdout 和 stderr。若程序依赖标准输入，请用管道或文件重定向提供数据：直接从终端读取仍会得到 EOF。调用方关闭的标准流会分别接到 `/dev/null`；关闭输入会读到 EOF，关闭输出则丢弃对应内容。检查外层管道、重定向顺序和生成的脚本，尤其要确认接收命令是否另有 `< file` 覆盖管道输入。

## Docker permission denied

先确认当前使用的是预期的 Docker 服务。仅当站点管理员允许访问该服务时，才在 Linux 上为当前用户添加 `docker` 组权限：

```sh
sudo usermod -aG docker "$USER"
```

然后退出并重新登录。

测试：

```sh
docker run --rm hello-world
```

## Podman machine 或 crun 报错

macOS 上 Podman 通过 Linux VM 运行。如果 Podman 无法连接：

```sh
podman machine list
podman machine start
```

如果看到类似报错：

```text
crun: create keyring ... Disk quota exceeded
```

这通常是 Podman/crun 状态或 Linux kernel keyring 配额问题，不是 TAFFISH app
自身问题。这里的 `Disk quota exceeded` 不一定表示文件系统磁盘满了。Podman/crun
可能会为容器创建 keyring；而 TAFFISH flow 在组合多个 taf app 时，可能会频繁启动
短生命周期容器，因此更容易暴露较低的 per-user keyring quota。

在 Linux 上，或者 macOS Podman Machine 使用的 Linux VM 内部，可以检查当前限制和
key 使用情况：

```sh
sysctl kernel.keys.maxkeys kernel.keys.maxbytes
cat /proc/key-users
```

macOS 用户需要先进入 Podman VM：

```sh
podman machine ssh
```

如果 key quota 对当前工作负载太小，可以由管理员调高。下面只是示例值，不是通用
默认值：

```sh
sudo sysctl -w kernel.keys.maxkeys=20000
sudo sysctl -w kernel.keys.maxbytes=2000000
```

如果需要在 Linux 中持久化：

```sh
sudo tee /etc/sysctl.d/99-taffish-podman-keyring.conf >/dev/null <<'EOF'
kernel.keys.maxkeys = 20000
kernel.keys.maxbytes = 2000000
EOF

sudo sysctl --system
```

具体数值应根据本机策略、用户数量和工作负载决定。共享服务器上不要随意修改 kernel
sysctl 设置，应先联系系统管理员。更多背景可参考 Linux kernel key service 文档以及
你的 Podman/Linux 发行版文档。

谨慎检查和清理：

```sh
podman system df
podman ps -a
podman container prune
podman machine stop
podman machine start
```

更强的清理：

```sh
podman system prune
```

只有确认未使用镜像和 volume 可以删除时，才使用：

```sh
podman system prune -a --volumes
```

## Apptainer 缺少 `mksquashfs`

Apptainer 把 Docker/OCI 镜像转换成 SIF 时，可能需要 `mksquashfs`。

安装：

```sh
sudo apt-get install -y squashfs-tools
```

如果 Apptainer 每次都把 SIF 转成临时 sandbox，可以安装：

```sh
sudo apt-get install -y squashfuse
```

减少常见 warning 的可选包：

```sh
sudo apt-get install -y fuse2fs gocryptfs
```

## Apptainer 提示 `no writable apptainer image directory found`

`taf install --system` 安装共享启动器，不预先拉取 Apptainer 镜像。运行时，TAFFISH 默认按以下顺序查找同名 SIF 文件：

```text
${TAFFISH_SYSTEM_HOME:-/opt/taffish}/images/sif
${TAFFISH_USER_HOME:-$HOME/.local/share/taffish}/images/sif
```

命中已有文件即可使用，目录无需可写。两处都没找到时，TAFFISH 才按相同顺序选择可写目录，或在已有且可写的父目录下创建 `sif` 目录。没有可用的写入位置时就会报这个错误。

先用实际运行 App 的普通账户补建个人目录，再重试原命令：

```sh
taf doctor --init --user
```

若仍报错，核对该账户的 `TAFFISH_USER_HOME` 和目录权限。不要用 `sudo` 运行 App 来填充缓存：即使传入 `-- --help`，也会执行镜像里的程序。需要共享镜像时，请管理员按[共享系统上的 Apptainer](system-administration.cn.md#共享系统上的-apptainer)准备已核验的 SIF。

## 构建镜像时 backend 不接受 Apptainer

`taf run --backend` 可以使用：

```text
docker, podman, apptainer
```

但 `taf build --image --backend` 当前接受的镜像构建后端是：

```text
docker, podman
```

对于已声明镜像和 Dockerfile 且转发 `--help` 的项目，可以这样操作：

```sh
taf build --image --backend docker
taf run --backend docker -- --help
```

这样不能用于镜像构建：

```sh
taf build --image --backend apptainer
```

## `taf check` 拒绝 `[smoke]`

从 TAFFISH `0.8.0` 开始，容器化 app 必须提供真实 `[smoke]` 元数据。
`taf check` 会校验这部分元数据，但不会在本地运行 smoke 命令。

常见原因：

- 声明了 `[container].image` 或 `[container].dockerfile` 的项目没有 `[smoke]`。
- `exist` 和 `test` 同时缺失或为空。
- `taf new --tool --docker` 生成的默认 `TODO` 占位还没有替换。
- `backend` 不是 `docker`、`podman` 或 `apptainer`。
- `timeout` 不是正整数。

最小示例：

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

默认值适用时，可以省略 `backend` 和 `timeout`。Smoke 检查应短小、确定、可重复。
镜像推送后，查看 Index 构建报告：**必需（required）** smoke 失败会阻止新版本收录；
**建议性（advisory）** smoke 失败会标明受影响的后端，但其他收录条件都满足时，版本仍可收录。

## smoke 命令因为嵌套引号失败

Smoke `test` 条目是 TOML 字符串，并会在 smoke 容器中通过 `sh -c` 执行。如果命令
本身需要引号，推荐在 shell 片段内部使用单引号：

```toml
[smoke]
test = ["python -c 'import vina, rdkit, meeko, gemmi, prody'"]
```

`\"` 这类 TOML basic string 转义是合法的，但多层嵌套引号更难审核，也更容易复制
出错。如果 index report 中出现 Python `SyntaxError`，并且代码看起来像以多余的引号
开头，应优先检查 `[smoke].test` 中的引号写法。

## 参数被 wrapper 处理而不是传给上游工具

在上游参数前使用 `--`：

```sh
taf-my-tool -- --help
taf run -- --help
```

如果不加 `--`，`--help`、`--version` 或 `--compile` 等参数可能会被 TAFFISH
wrapper 自己处理。

这两条是直接运行。预览第一条用 `taf-my-tool --compile --help`，不要再加启动器的 `--`。内联调用会补 `--compile`，同样不带这个分隔符。上游自己需要的 `--` 仍要保留。若 `taf-my-tool -- sample.fa` 尝试运行 `sample.fa`，请查看[命令模式](taf-script-tutorial.cn.md#wrapper-calls)：对本例应写 `taf-my-tool my-tool sample.fa`。

路径被拆开或括号触发语法错误时，检查 `::*ARGV*::` 和命令模式拼出的 shell 文本。调用端加引号并不能保证下一层仍收到原值。核对实际接收端的参数个数、顺序和原值；外层 `sh -n` 通过不代表容器内 Bash 正文有效。

## `exec`: executable file not found

简单容器 wrapper 中不要这样写：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
exec my-tool ::*ARGV*::
```

根据生成的运行方式，`exec` 可能会被传给容器当成可执行文件名。由于 `exec` 是
shell builtin，容器运行时可能报错：

```text
exec: "exec": executable file not found in $PATH
```

使用：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

## 镜像里有工具但运行时找不到

现象：

```text
my-tool: executable file not found in $PATH
```

或者对于具体 app：

```text
augustus: executable file not found in $PATH
```

如果工具确实安装在正确的镜像里，请检查宿主机当前目录。普通 CLI 默认把用户家目录和当前工作目录挂载到容器内的相同路径，并沿用当前工作目录。挂载会遮住镜像中同一路径下的内容。

高风险宿主机工作目录包括：

```text
/bin
/usr/bin
/usr/local/bin
/lib
/usr/lib
/opt
```

例如镜像把 `augustus` 安装在 `/usr/bin`，而你在宿主机 `/usr/bin` 下运行
`taf-augustus`，bind mount 可能覆盖容器原本的 `/usr/bin`。容器可以启动，但原本
在 `/usr/bin` 里的工具被遮住了。

修复方式：

```sh
mkdir -p ~/work/taffish-runs/augustus-test
cd ~/work/taffish-runs/augustus-test
taf-augustus -- --help
```

切换到项目、数据或临时目录可以避免遮住系统路径，但不会取消[家目录挂载](security-model.cn.md#容器运行边界)。

## 镜像存在于一个后端但另一个后端找不到

如果用 Docker 构建镜像，却用 Podman 运行，Podman 可能看不到 Docker 的镜像。

构建和运行时使用同一个后端。如果[复用已有镜像](container-apps.cn.md#本地测试)且未声明 Dockerfile，跳过构建，确认所选后端能访问该镜像：

```sh
taf build --image --backend docker
taf run --backend docker -- --help
```

或者：

```sh
taf build --image --backend podman
taf run --backend podman -- --help
```

`taf run --backend` 的选择优先于 `TAFFISH_CONTAINER_BACKEND`。从 0.13.2 起，这一选择沿自动编译的 `[[taf: ...]]` 逐层传递，即使父级没有容器。含 `container` 的标签（包括 `<docker/container:...>`）都使用这个选择；不可用时编译失败。若子步骤必须用其他后端，只列具体后端，例如 `<taf-app:podman:...>`。手写 shell 调用不在传递链内，`taf run -- --backend docker` 则把选项交给 App。

对于已经安装好的 `taf-*` 命令，或者直接使用 `taffish` 编译时，不会经过
`taf run --backend`。如果需要让泛化 `<container:...>` 标签使用某个指定后端，
可以设置 `TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker`：

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
```

这仍然不会覆盖显式的 `<docker:...>`、`<podman:...>` 或 `<apptainer:...>` 标签。

如果问题不是后端选择，而是单次 runtime 策略，应使用 backend-specific runtime 参数环境变量。例如在 ARM 主机上需要运行 amd64 Docker/Podman 镜像：

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
```

这些变量只用于本地策略。如果 app 本身正常运行就需要 backend-specific 参数，例如
GPU 访问，应在 app 源码中用 `$@[target: args]` 声明。

## 获取更多上下文

普通用户先看 [TAFFISH 快速开始](quick-start.cn.md)；共享部署先看
[TAFFISH 系统管理员指南](system-administration.cn.md)。

有用的命令：

```sh
taf doctor
taf config
taf history
taf which APP_OR_COMMAND
taf info APP_OR_COMMAND
```

对于 app 项目：

```sh
taf check
taf compile -- --help
taf run -- --help
```
