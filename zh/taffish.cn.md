# 什么是 TAFFISH

[English](../en/taffish.en.md) | [中文](taffish.cn.md)

TAFFISH 把生物信息学工具和轻量流程封装成带版本号的 shell 命令。例如，`taf-fastqc-v0.12.1-r1`
固定使用 FastQC 0.12.1 的第 1 个 TAFFISH 包装修订。升级到其他修订后，只要保留这版安装，
旧脚本仍可调用它。结果能否重现还取决于输入、参数、数据库、运行环境等条件。

**TAFFISH 0.13.2** · 用 `taf --version` 核对本机版本。[Core 发布页](https://github.com/taffish/taffish/releases) · 旧版文档 [0.13.1](https://github.com/taffish/taffish-docs/tree/v0.13.1) / [0.13.0](https://github.com/taffish/taffish-docs/tree/v0.13.0) / [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0)

三个命令各有分工：

- `taf` 查找和安装 App，也用于创建、检查、运行、构建和发布项目。
- `taffish` 把 `.taf` 源码编译成可检查的 POSIX shell 脚本。
- `taffish-mcp` 通过标准输入输出向 AI 客户端提供本机查询和规划。默认允许管理写入，关闭执行。

## 目录

- [设计目标](#设计目标)
- [安装](#安装)
- [用户级与系统级作用域](#用户级与系统级作用域)
- [`taffish` 编译器](#taffish-编译器) · [定位编译错误](#compiler-feedback)
- [`.taf` 文件结构](#taf-文件结构)
- [参数语法](#参数语法)
- [内置运行标签](#内置运行标签)
- [`taf` CLI](#taf-cli)
- [MCP / AI 集成](#mcp--ai-集成)
- [运行时配置与镜像源](#运行时配置与镜像源)
- [开源与源码构建](#开源与源码构建)
- [TAFFISH app 项目结构](#taffish-app-项目结构)
- [推荐开发流程](#推荐开发流程)
- [Tool 与 Flow 的区别](#tool-与-flow-的区别)
- [当前边界](#当前边界)

## 设计目标

把分析脚本交给同事时，对方可以从带版本的命令名看出你用了哪个版本，在另一台满足运行条件的机器上安装同版工具，再按需要修改输入和参数。TAFFISH 用可执行包描述命令的用法和运行条件。

- 每个 app 有明确的名称、版本、release 和命令名。
- 每个 app 的运行逻辑写在 `.taf` 文件里。
- 每个 app 可以选择绑定容器镜像。
- 每个 app 可以被构建成版本化命令，例如 `taf-blast-v2.17.0-r1`。
- 每个 app 可以被 TAFFISH Hub 索引，并通过 `taf update` / `taf install` 安装。
- flow app 可以声明并调用其他 taf app，完成轻量组合。

Nextflow、Snakemake 等系统仍可负责 DAG 编排、
调度、缓存与流程级可复现，并把已安装的 `taf-*` 命令作为普通 shell 命令调用。

## 安装

首次使用请按[快速开始](quick-start.cn.md#install)选择平台、来源和安装范围。标准个人安装在交互式 Bash 或 Zsh 中会按需设置 `PATH`。希望自行管理时加 `--no-modify-path`。升级或回退前先看[迁移检查](quick-start.cn.md#migration)，尤其要检查共享历史文件和个人命令目录的符号链接。

安装完成后打开新终端，或按安装器提示设置当前终端的 `PATH`，再检查三个程序。

```sh
command -v taf
command -v taffish
command -v taffish-mcp
taf --version
taffish --version
taffish-mcp --version
taf doctor --user
```

三个命令应来自同一套安装。同一版本可能有多个构建，必要时对照安装收据核实。
升级时，若 `TAFFISH` 或 `PATH` 已选中新编译器，可继续使用标准启动器。以前导出的 Shell 脚本需重新生成。
运行预构建程序无需另装 Lisp；`taf doctor` 列出的工具由不同任务使用，不必全部装齐。

| 默认位置 | 个人安装 | 系统安装 |
| --- | --- | --- |
| 核心命令 | `~/.local/bin` | `/usr/local/bin` |
| App 命令 | `~/.local/share/taffish/bin` | `/usr/local/bin` |
| 数据目录 | `~/.local/share/taffish` | `/opt/taffish` |

## 用户级与系统级作用域

TAFFISH 把用户级状态和系统级状态彼此分开。支持作用域的 `taf` 命令接受
`--user` / `-u` 与 `--system` / `-s`，并且每次调用都默认使用用户级作用域。
把核心二进制安装到系统目录，并不会让后续命令自动使用系统级状态。

在个人范围和共享范围分别查看已有安装：

```sh
taf list --user
taf list --system
```

`taf doctor --init` 会补建所选范围缺少的目录。管理系统级 App 时，从 `taf update` 到安装、
预演、执行和核对结果都要使用 `--system`。

写入系统级状态需要相应权限。查询时通常不必提权，例如 `taf search --system fastqc`、
`taf list --system` 和 `taf which --system fastqc 0.12.1-r1`。共享工作站、
服务器、HPC 登录节点、全局补全、配置继承、升级与卸载的完整说明见
[TAFFISH 系统管理指南](system-administration.cn.md)。

## `taffish` 编译器

`taffish` 的直接职责是把 `.taf` 文件编译成 shell：

```sh
taffish path/to/main.taf [ARGS...]
```

也可以从标准输入读取：

```sh
taffish -- < path/to/main.taf
```

查看版本和帮助：

```sh
taffish --version
taffish --help
```

将下面的最小示例保存为 `hello.taf`。

```taf
<shell>
echo "hello from TAFFISH"
```

编译它：

```sh
taffish hello.taf
```

`taffish` 输出生成的 shell 脚本。检查其中的 `echo` 行即可。实际执行通常由 `taf run` 或构建后的 `taf-*` 命令完成。

<a id="compiler-feedback"></a>

### 定位编译错误

以下示例只编译，不会读取示例数据文件。第一条故意省略必填的位置参数，预期退出码为 1。

```sh
printf '%s\n' '<shell>' 'cat "::$1::"' | taffish --
```

0.13.2 的诊断指出第 2 行第 6 列的 `::$1::` 缺少参数。保留占位符，把带空格的路径作为一个参数传入，再编译一次。

```sh
printf '%s\n' '<shell>' 'cat "::$1::"' | taffish -- 'demo reads.txt'
```

应看到 `cat "demo reads.txt"`。用自己的脚本时，按诊断提供的行列和提示检查源码、调用参数与生成的 shell。再试试为[输入和输出分别传参](taf-script-tutorial.cn.md#diagnose)。

## `.taf` 文件结构

`.taf` 文件由若干行组成。每一行会被识别为以下类型之一：

- 空行
- 注释行：去掉前导空格后以 `#` 开头
- 主标签：`ARGS` 或 `RUN`
- 子标签：`<...>`
- 普通代码行

完整结构通常是：

```taf
ARGS
<(--/-n)name>
  world

RUN
<shell>
echo "hello, ::name::"
```

主标签是 `ARGS` 或 `RUN`；子标签包括 `<shell>`、`<container:...>`、
`<taffish>` 和 `<taf-app:...>`。

如果 `.taf` 文件第一条有效行就是普通代码，TAFFISH 会自动补成：

```taf
RUN
<taffish>
...
```

如果第一条有效行是 `<...>` 子标签，TAFFISH 会自动补一个 `RUN`。因此最短形式也可以直接写：

```taf
<shell>
echo "hello"
```

## 参数语法

TAFFISH 使用 `::...::` 表示参数插槽。编译时，插槽会根据传入参数、默认值和内置上下文被解析并替换。

最短形式可以直接在 `RUN` 中写参数插槽：

```taf
<shell>
echo "input: ::!(--/-i)input::"
echo "name: ::(--/-n)name=world::"
```

更推荐的写法是使用 `ARGS` 显式声明参数，再在 `RUN` 中引用：

```taf
ARGS
<!(--/-i)input>
<(--/-t)threads>
  4

RUN
<shell>
my-tool --input "::input::" --threads "::threads::"
```

`ARGS` 中每个 `<...>` 子标签声明一个参数。子标签下面的正文是默认值；如果用户传入了对应参数，用户输入会覆盖默认值。

标量按原文替换。示例中的引号可保留可信路径中的普通空格，不能转义任意 shell 字符。
先检查生成的脚本；`sh -n` 只能检查语法，不验证命令行为。

### 参数 DSL

`<...>` 和 `::...::` 内部使用同一套参数 DSL：

```text
!(--/-i)input        required option: --input / -i
(--/-t)threads=8    option with inline default
(--/-v)verbose?     boolean flag
%(--/-x)internal=1   hidden option with default
$1                   positional argument
(@:)blast-step       block / slot argument
```

常用前缀和后缀：

- `!` 表示必需参数。
- `%` 表示隐藏参数，适合内部默认值或不希望暴露给普通用户的参数。
- `?` 表示布尔 flag。出现时在参数绑定中为真，未出现时为空或类似 false 的空值；不要依赖固定的
  `true` / `false` 文本输出。
- `=` 表示默认值。
- `::$1::`、`::$2::` 表示从用户输入中读取的位置参数。
- `--` 可以自动展开成长参数名，例如 `(--/-)name` 对应 `--name` 和 `-n`。
- `-` 可以自动展开成短参数名，例如 `(--/-)threads` 对应 `--threads` 和 `-t`。

默认值可以引用其他参数：

```taf
ARGS
<name>
  sample
<message>
  hello, ::name::
<command>
  --sample ::name:: --threads ::(--/-t)threads=4::

RUN
<shell>
echo "::message::"
echo "::command::"
```

在 `ARGS` 的正文里，`::name::`、`@name` 和 `@{name}` 都可以引用另一个参数。推荐优先使用 `::name::`，因为它和 `RUN` 中的参数插槽保持一致，也方便 TAFFISH 从默认值中抽取内层参数。

`@name` 和 `@{name}` 是默认值表达式语法，适合保留给拼接场景，尤其是写在参数 DSL 的默认值里：

```taf
ARGS
<name>
  sample

RUN
<shell>
echo ::(--/-p)prefix=out-@{name}::
```

当引用后面紧跟字母、数字、`-` 或 `_` 时，使用 `@{name}` 可以避免边界歧义。

### `@:` 块参数

`(@:)name` 是 TAFFISH 参数系统里很重要的块参数。它会创建一个命名 slot，例如：

```taf
ARGS
<!(--/-q)query>
<(--/-d)db>
  nt
<(--/-of)outfmt>
  6

<(@:)blast-step>

RUN
<taffish>
[[taf: taf-blast-v2.17.0-r1 blastn -db ::db:: -query ::query:: -outfmt ::outfmt:: ::(@:)blast-step::]]
```

这里 `blast-step` 不是一个普通字符串参数，而是一个命名 step 参数槽。正式 flow 中推荐让它默认
为空：`db`、`query`、`outfmt` 这类 flow 自己管理的稳定参数直接写在命令本体中，
`::(@:)blast-step::` 只在用户显式传入 `@blast-step: ... @:` 时追加底层 BLAST 原生参数。
这样开发者可以：

- 对外暴露领域化参数，例如 `query`、`db`、`outfmt`。
- 把 flow-managed 默认参数和高级用户追加参数区分开。
- 在 flow 中保持真实 `[[taf: ...]]` 调用清楚可审计。
- 给高级用户保留按步骤追加原生参数的入口。

从命令行层面看，`(@:)blast-step` 对应 `@blast-step:` 这个 slot。普通用户通常不需要直接使用
slot；app 作者更多是用它在 `.taf` 内部为真实工具调用提供默认空的高级追加参数入口。

在 flow app 中，推荐让每个真实分析型 `[[taf: ...]]` 调用点都有一个语义清楚的
`(@:)xxx-step` 参数块，并在调用处写入 `::(@:)xxx-step::`。这样普通用户可以继续使用
flow 的领域级参数，而高级用户仍能按步骤传递底层工具原生参数。`::(@:)xxx-step::` 默认
必须展开为空，不应在源码、模板、shell 变量或 helper script 中预填默认参数；不传任何
`@step:` 参数时，flow 仍应能完整运行。

### 内置参数

内置参数包括：

```text
::*USER*::
::*HOMEDIR*::
::*WORKDIR*::
::*LOADDIR*::
::*ARGV*::
::*CMD*::
::*CPUS*::
::*CONTAINER*::
```

示例：

```taf
<shell>
echo "user   : ::*USER*::"
echo "workdir: ::*WORKDIR*::"
echo "argv   : ::*ARGV*::"
```

最后一行展示拼接后的 shell 文本，不保留原始 argv 边界。普通占位符也插入原始
文本；显式传入的 `@:` 参数块则逐 token 编码。不要用展示文本充当安全的参数转发。
详见 [TAF 脚本教程](taf-script-tutorial.cn.md#wrapper-calls)。

从 0.13.2 起，`::*WORKDIR*::` 和 `::*LOADDIR*::` 保留原生路径，包括字面方括号。手写 Shell 仍需检查引号，避免未加引号的 `sample[1]` 匹配到 `sample1`。

TAFFISH 的转义不是通用 shell 风格转义，只有少数语法字符会被特定解析器消费。

`.taf` 词法层只识别这些转义：

```text
\:  -> :
\<  -> <
\#  -> #
\\  -> \
```

其他反斜杠序列会按原样保留。比如 `\@` 不是 `.taf` 词法层转义；它只会在 `ARGS` 默认值表达式中被参数解析器解释为字面量 `@`。

`ARGS` 默认值表达式支持这些转义：

```text
\@  -> @
\{  -> {
\}  -> }
\\  -> \
```

## 内置运行标签

运行标签是编译期分发标记。它们决定标签下面的正文会以什么方式被 emit 成 shell。
本节示例会同时给出 `.taf` 源码和“简化后的编译结果形态”。真实生成脚本还会包含
注释、检查、临时路径和 backend 检测等细节。

### `<shell>`

`<shell>` 表示下面的内容就是 shell 代码：

```taf
<shell>
echo "hello"
pwd
```

简化后的编译形态：

```sh
#!/bin/sh
echo "hello"
pwd
```

`<shell>` 不会进入容器。它在宿主机 shell 上运行，因此使用宿主机命令、宿主机
`PATH` 和宿主机工作目录语义。

### `<container:IMAGE>`

`<container:IMAGE>` 表示用可用的容器后端运行下面的 shell。`container` 是泛化后端，会根据环境选择 `apptainer`、`podman` 或 `docker`。

```taf
<container:ghcr.io/taffish/fastqc:0.12.1-r1>
fastqc --version
```

简化后的编译形态：

```sh
# 选择一个 backend，例如 podman
if ! podman image exists ghcr.io/taffish/fastqc:0.12.1-r1; then
  podman pull ghcr.io/taffish/fastqc:0.12.1-r1 >&2 || exit "$?"
fi
podman run --rm -i \
  -w "$PWD" \
  -v "$HOME:$HOME" \
  -v "$PWD:$PWD" \
  -e "HOME=$HOME" \
  -e "USER=$USER" \
  ghcr.io/taffish/fastqc:0.12.1-r1 \
  fastqc --version
```

Docker、Podman 和 Apptainer 的具体命令会不同，但重要模型是一致的：

- TAFFISH 会选择一个容器 backend。
- 按需检查或拉取镜像。自动拉取的输出写入 stderr；[拉取失败](container-apps.cn.md#image-pulls)时脚本停止。
- 把容器内工作目录设置为当前 TAFFISH workdir。
- 按相同路径挂载主目录和工作目录。0.13.2 为自动挂载及容器工作目录加引号，保留空格和方括号。
- 传入 `HOME`、`USER` 等常见环境变量。
- 标签正文中的命令会在容器镜像内部执行。

由于当前 workdir 会按相同路径挂载进容器，不要在会和容器内部关键路径冲突的宿主机
目录下运行容器化 taf app，例如 `/bin`、`/usr/bin`、`/usr/local/bin`、`/lib`、
`/opt`，或者上游工具实际安装所在目录。宿主机 bind mount 可能遮住镜像中原本的
同名目录。例如在宿主机 `/usr/bin` 下运行容器化 app 时，挂载可能遮住容器自己的
`/usr/bin`，导致明明安装在容器里的工具变成“找不到”。建议在项目目录、数据目录或
临时工作目录中运行 taf app。

也可以明确指定后端：

```taf
<docker:ghcr.io/taffish/fastqc:0.12.1-r1>
fastqc --version
```

对使用通用标签的 FastQC 包装项目，可以在运行时指定后端：

```sh
taf run --backend docker -- --version
```

`--backend` 对候选含 `container` 的标签生效，包括 `<docker/container:...>`。从 0.13.2 起，`taf run` 的显式选择会传到 Flow 每一层自动内联调用。只列具体后端的标签仍按声明顺序选择，见[选择后端](container-apps.cn.md#backend-selection)。

对于已经安装好的 `taf-*` 命令，或者直接使用 `taffish` 编译时，可以设置
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker`，在运行时强制通用
`<container:...>` 标签使用指定后端：

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 [ARGS...]
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile [ARGS...]
```

这个环境变量不会覆盖显式的 `<docker:...>`、`<podman:...>` 或
`<apptainer:...>` 标签。使用 `taf run` 时，`--backend` 的优先级高于
`TAFFISH_CONTAINER_BACKEND`。

应用本身的后端参数写在标签的 `$` 后。多个匹配的 `@[target: args]` 块按源码顺序追加：

```taf
<container:ghcr.io/taffish/my-tool:1.0.0-r1$@[all: --network host][docker/podman: --security-opt=label=disable]>
my-tool --help
```

target 可以是 `all`、作为 `all` 别名的 `container`、`docker`、`podman`、
`apptainer`，也可以是 `docker/podman` 这样的后端组合。这类 tag 参数用于 app
实现本身的运行需求。例如某个被封装的 app 必须使用 GPU 才能正常工作时，应在
`src/main.taf` 中声明对应后端的 GPU 参数：

```taf
<container:ghcr.io/taffish/my-gpu-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-gpu-tool --help
```

本地 runtime policy 则应放在环境变量里：

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_APPTAINER_RUN_ARGS="--bind /scratch:/scratch" taf-my-tool ...
```

这些变量用于单次运行、机器、集群、平台或站点策略。它们会追加 backend-specific
runtime 参数，但不会修改 app 源码。

项目已声明镜像和 Dockerfile 时，使用同一后端构建和测试本地镜像。这里假设包装命令会转发 `--help`：

```sh
taf build --image --backend docker
taf run --backend docker -- --help
```

若只是本地镜像存在于特定引擎，请用上述选项或环境变量。仅当 App 确实依赖特定后端时，才在源码中指定：

```taf
<taf-app:podman:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --help
```

### `<taffish>`

`<taffish>` 是 flow 常用标签。它允许在 shell 中嵌入其他 taf app：

```taf
<taffish>
[[taf: taf-fastqc-v0.12.1-r1 fastqc sample.fq]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc .]]
```

嵌入语法是：

```text
[[taf: taf-command args...]]
```

运行生成的 Flow 时，子命令先在该块的前置部分编译，再执行块正文。仅编译父 Flow
不会运行分析。内联调用须写在一行，起止标记来自源码，参数值不能创建或结束调用。
管道和重定向放在 `]]` 外；这条解析规则不会转义 shell 文本。

在正式 flow 中，`[[taf: ...]]` 应写在真正执行该工具的代码位置。不要把所有 taf 依赖集中
放在文件开头的 dummy block 或 `if false` 中，再通过变量、裸 wrapper 或生成脚本间接运行。
除少量 shell/coreutils 通用命令外，非 shell 原生的生信、统计、绘图、数据库和模型相关
命令都应通过显式版本化的 taf app 调用。

子命令编译成功后，还要处理运行时的失败。下方简化脚本保留了父流程中的 `|| exit 1`，因此 FastQC 失败时不会运行 MultiQC。

```sh
taffish_tmpdir=$(mktemp -d) || exit 1
taf-fastqc-v0.12.1-r1 --compile fastqc sample.fq > "$taffish_tmpdir/step-1.sh" || exit 1
taf-multiqc-v1.35-r2 --compile multiqc . > "$taffish_tmpdir/step-2.sh" || exit 1
chmod +x "$taffish_tmpdir"/step-*.sh || exit 1
"$taffish_tmpdir/step-1.sh" || exit 1
"$taffish_tmpdir/step-2.sh"
```

如果只想输出字面量 `[[taf: ...]]`，可以在 `<taffish>` block 中用 `\[` 或 `\]` 转义方括号：

```taf
<taffish>
echo \[[taf: taf-example arg]]
```

### `<taf-app:...>`

`<taf-app:...>` 是工具项目常用的顶层标签。`taf new my-tool --tool` 会生成使用它的示例。

例如一个容器化 tool app：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --input "::!(--/-i)input::" --output "::!(--/-o)output::"
```

构建后的命令会把 `.taf` 编译为 shell 并执行。用户调用时看到的是普通命令，但内部仍然由 TAFFISH 编译和调度。

对于 shell tool app：

```taf
<taf-app:shell>
my-tool ::*ARGV*::
```

当用户运行 `taf-my-tool -- --alpha 1` 时，简化后的编译形态是：

```sh
#!/bin/sh
my-tool --alpha 1
```

对于容器化 tool app：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

当用户运行 `taf-my-tool -- --alpha 1` 时，简化后的编译形态是：

```sh
#!/bin/sh
# 按上文描述选择、拉取并运行容器
podman run --rm -i \
  -w "$PWD" \
  -v "$HOME:$HOME" \
  -v "$PWD:$PWD" \
  ghcr.io/taffish/my-tool:0.1.0-r1 \
  my-tool --alpha 1
```

`--help`、`--version` 和 `--compile` 由构建出的启动器处理。只有直接运行时，启动器才消耗开头的 `--`。不要把它带入 `--compile` 后的参数、内联调用或 MCP 的原始 `args`。见[同一命令的四种写法](taf-script-tutorial.cn.md#wrapper-calls)。
之后，`<taf-app:...>` 会检查收到的第一个参数：去掉首尾空格和制表符后非空且不以 `-`
开头时，把所有参数用空格连接成命令，替换原正文。例如 `taf-my-tool helper --help`
运行同一环境中的 `helper`。`command_mode = false` 不能关闭这个行为。
`::*ARGV*::` 和命令模式都会拼接 shell 文本；父级参数块保留的参数边界可能在子步骤丢失。

## `taf` CLI

`taf` 是 TAFFISH 的开发和包管理命令。主要命令分为三类。

### 项目命令

按需要选择一种骨架。默认创建 Flow，普通工具可省略 `--docker`：

```sh
taf new my-flow --flow
taf new my-tool --tool --docker
```

在已经实现 `--input` 的项目目录中，以下四步分别检查项目、输出 shell、实际运行、构建启动器：

```sh
taf check
taf compile -- --input sample.fa
taf run -- --input sample.fa
taf build
```

`taf run` 使用工作树，`target/<command>-v<version>-r<release>` 使用构建时冻结的源码和文档。
修改源码后请重新构建。`taf build` 默认不构建镜像；发布前的准备见[推荐开发流程](#推荐开发流程)。

从 0.13.2 起，运行脚本和启动器写为 UTF-8。`taf run` 将非终端 stdin、stdout 和 stderr 按原始字节传给子进程，不对管道数据转码。终端输入仍返回 EOF；已关闭的标准流分别接到 `/dev/null`，关闭输入读到 EOF，关闭输出则丢弃该路内容。

### Hub 命令

先更新个人索引，再查询本地缓存。若个人目录已安装 FastQC `0.12.1-r1`，请跳过最后一行安装预览。

```sh
taf update
taf search fastqc
taf list --online
taf info fastqc 0.12.1
taf install --dry-run fastqc 0.12.1-r1
```

只知道用途时可[按关键词搜索](taffish-hub.cn.md#local-search)。从 0.13.1 起，`taf search` 会检索推荐版本的元数据，匹配范围和结果顺序可能与旧版不同。脚本需要固定版本时，用 [`taf info --compact --json`](index-json-spec.cn.md#compact-query) 核对 `version_id`，下次用返回的 `selector` 指定该版本。例如，完整 ID 为 `v1.0-r1` 时，传入 `vv1.0-r1`，因为选择器会去掉一个前导小写 `v`。

不指定版本时使用包的推荐版或命令的默认版。`taf info` 和普通索引安装 `taf install` 也接受上游版本。两者按原文精确匹配，选择包装号最大的已收录版本（包括预发布，`r10` 高于 `r2`），找不到就报错。
如需锁定某次包装，写全 `0.12.1-r1` 或用 `taf-fastqc-v0.12.1-r1`。
批量安装先检查所有直接目标；后续下载或构建失败时，已装好的项目可能保留。

若使用系统级 Core 和 Apptainer，首次运行前先用个人账号执行 `taf doctor --init --user`，补建个人缓存目录。

以下第一条会实际安装，需要 Git；已安装该版时请跳过。最后三条分别显示包装版本、预览生成的 shell、
运行 FastQC 查看上游版本。只有最后一条会启动工具，需要容器后端，首次运行可能下载镜像。

```sh
taf install fastqc 0.12.1-r1
taf list
taf which taf-fastqc-v0.12.1-r1
taf-fastqc-v0.12.1-r1 --version
taf-fastqc-v0.12.1-r1 --compile --version
taf-fastqc-v0.12.1-r1 -- --version
```

`taf-fastqc` 这样的别名指向同一范围和命令目录中已安装的最高版本，不一定是索引推荐版本。
私有项目可以用 `taf install --from /path/to/my-tool` 安装当前工作树，无需更新索引，
也不会自动安装依赖。公开索引升级不会自动替换私有安装。

维护前，在原安装范围执行 `taf update`，然后按需查询或预演：

```sh
taf outdated --json
taf upgrade
taf upgrade --interfaces --all-installed
taf install --all-installed --repair
taf prune
taf uninstall --dry-run fastqc 0.12.1-r1
```

- `taf update` 获取索引并检查可选的 Catalog v2 清单，不批量下载描述或修改已装 App。清单失败时留意警告，索引更新仍可能成功。
- 安装时按完整包装版选择随包文件、按需下载的独立资料或无推荐。资料被拒绝不会撤销已成功的 App 安装。
  `taf outdated --json` 分别报告软件和资料状态。`--interfaces` 加 `--yes` 只更新[参数资料](app-interfaces.cn.md)，不重建 App。
- `taf install --all`、`taf upgrade`、`taf install --all-installed --repair` 和 `taf prune` 默认预演，确认后加 `--yes`。
  升级不自动降级，清理只移除可判定更旧且已有同源、已验证目标版本的安装。修复可能重建 App。
- 单独安装、单版修复和卸载要显式加 `--dry-run` 才只预演。修复、卸载和本地定位指定版本时请用完整 ID。
  更多示例见 [Hub 指南](taffish-hub.cn.md)。

### 系统命令

```sh
taf doctor
taf config
taf history
```

`taf doctor` 诊断环境，`--init` 才会补建目录。`taf doctor index` 和 `taf doctor hub`
分别离线检查索引与安装。`taf config language zh` 设置人类可读输出，改为 `auto`
会跟随区域设置，无法识别时回退到英文。JSON 和 MCP 字段不翻译。

即使使用系统安装的 App，历史默认仍写到个人数据目录下的 `logs/history.jsonl`。
`taf history --path` 只显示这个默认文件。非空的 `TAF_HISTORY_FILE` 只改变启动器的写入位置，
不会改变 `taf history` 读取或 `--clear` 清空的文件。

当前写入端与清空操作使用对应文件旁的 `.lock` 文件。它只锁历史操作，工具仍可并行。
写入等待锁超过 5 秒会跳过本条，不改变工具退出码。启动器默认异步写入，`TAF_HISTORY_MODE=sync`
会等待写入尝试结束。旧启动器沿用构建时的写法。升级或回退前停下所有共享写入者，包括后台进程，
逐一核对实际文件和相邻锁文件；不要直接删锁。详见[迁移检查](quick-start.cn.md#migration)。

## MCP / AI 集成

[随包 Skill](agent-skill.cn.md) 可帮助 AI 助手查阅公开资料、整理你提供的记录，不要求先注册 MCP。
安装器不会自动改写客户端的 MCP 配置。要核对本机安装，先确认助手实际使用的连接。
下面是支持 `mcpServers` 的客户端的只读示例。请将 `command` 替换为核实过的绝对路径。

```json
{
  "mcpServers": {
    "taffish": {
      "command": "/absolute/path/taffish-mcp",
      "env": {"TAFFISH_MCP_MODE": "readonly"}
    }
  }
}
```

用 `taffish_get_version` 和 `tools/list` 确认模式和工具。只读连接仍可读取本机数据。例如，`taffish_list_history` 只查当前用户的历史，读取前须获许可，分享前请核对路径和参数中是否包含敏感信息。

如果 `taffish_search_apps` 声明支持 `compact`，可用精简分页查本机索引。找到候选后还须确认已安装的版本和范围。用 `taffish_get_app_interface` 核对该版参数，按需查单个参数。在判断组合限制和风险前，读取对应的完整规则，再用 `taffish_plan_invocation` 预览。
预览、执行资格、用户批准和实际运行是不同状态。

- `readonly`：允许查询、编译和预演，禁止管理写入和执行。
- `classic`：默认模式。允许经授权的项目和安装管理写入，关闭执行。
- `execute`：禁止管理写入。配置内置执行器、隔离权限及本机镜像后，只有符合限制的冻结计划才可送审。
  用户本人须在独立终端核对批准，助手不得代批。受控执行限本机 Docker 或 Linux Podman，不支持 Apptainer 和嵌套 App。

MCP 不开放任意宿主 shell、直接 `taf run` 或发布。详见 [MCP 指南](taffish-mcp.cn.md)和[客户端配置](mcp-clients.cn.md)。

## 运行时配置与镜像源

`taf` 提供运行时配置，用于支持镜像源和自定义来源。默认配置路径是：

```text
用户级 = ~/.local/share/taffish/config.toml
系统级 = /opt/taffish/config.toml
```

查看当前生效配置：

```sh
taf config --user
taf config path --user
```

GitHub 安装器默认沿用内置设置或已有配置。Gitee 安装器默认在缺少配置时创建 `china` 配置。切换下载站点不会自动改写已有配置。正常保留文件时可看到 `config=skipped`，若显示 `config=warning`，先检查路径和现有配置。只有上述路径还没有文件且需要写入 GitHub 配置时，才运行下面的命令。

```sh
taf config init --user --github
```

或在尚无配置时选择中国镜像。已有配置请先核对并备份，不要直接覆盖：

```sh
taf config init --user --china
taf update --user
```

中国镜像 profile 是一个简单模板：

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

`[index].url` 控制 `taf update` 默认下载哪个静态 index。`[[source.rewrite]]`
会在 `taf install` clone app 仓库时重写 canonical app 仓库 URL。用户或维护者
也可以用同样机制配置内部 Git 服务，只要镜像端提供兼容仓库、tag 和相同的
TAFFISH index schema。

## 开源与源码构建

Common Lisp 实现已经在 [taffish/taffish](https://github.com/taffish/taffish)
中发布，使用 Apache License 2.0 授权。

源码仓库会构建三个命令行入口：

```text
taf
taffish
taffish-mcp
```

源码构建主要面向贡献者、维护者、打包者，以及需要检查或修改实现的用户。普通用户
仍然建议使用标准安装器安装预构建二进制。

源码侧常用文档：

- [从源码构建](https://github.com/taffish/taffish/blob/main/docs/dev/zh-CN/build-from-source.md)
- [源码树开发文档](https://github.com/taffish/taffish/tree/main/docs/dev/zh-CN)
- [贡献指南](https://github.com/taffish/taffish/blob/main/CONTRIBUTING.md)
- [安全策略](https://github.com/taffish/taffish/blob/main/SECURITY.md)

0.13.2 源码随附 Han Lisp 0.5.1。预构建程序不需要另外安装 Han。
macOS 发行构建使用关闭 core 压缩支持的 SBCL，普通 Homebrew SBCL 构建仍可能需要 `zstd`。
Linux x86-64 发行构建使用 LispWorks，运行时条款另列；目标环境除 glibc 2.17 或更高版本外，
还要检查内核及宿主策略对 `getrandom`、带封印的 `memfd_create` 和 `/proc/self/fd` 的支持。

从源码开发时需准备相应 Lisp 实现及其依赖。Linux x86-64 构建还需要 C11 编译器 `cc` 和系统开发头文件。
CCL 和 ECL 可用于开发，macOS CCL 仍有偶发原生异常。请按所选源码版本查阅构建文档。
Han 使用 MIT 许可，其他捆绑组件遵循各自许可。

## TAFFISH app 项目结构

用 0.13.2 的 `taf new my-tool --tool` 创建项目后，可看到以下基础结构。

```text
my-tool/
  taffish.toml
  src/main.taf
  docs/help.md
  docs/interface.cwl
  target/.gitkeep
  README.md
  LICENSE
  .gitignore
  release.md
```

`docs/help.md` 是启动器显示的终端帮助。`docs/interface.cwl` 是独立的英文 `help-v1` 描述模板。
`release.md` 是 Git 忽略的本地草稿；`target/` 只跟踪占位文件，不提交启动器和冻结快照。
`--docker` 另生成 `docker/Dockerfile` 和 `.github/workflows/build-image.yml`，
`--no-actions` 只省略后者。

工具示例（`taffish.toml`）：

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

Flow 示例（独立项目）：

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

容器化工具还需核对镜像和 [smoke 检查](container-apps.cn.md)。镜像标签要和包装版本完全一致。
本地构建不会自动遍历平台；发布工作流必须核全声明平台。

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

对于容器化 app，`[smoke]` 是可发布元数据的一部分。`taf check` 会校验它并拒绝默认
`TODO` 占位；真正的 smoke checks 由 Hub/index 自动化在镜像可用后对新版本执行。

对于 flow 依赖：

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

若需要同一依赖的多个版本，可用数组表示这些版本都必须安装。以下用假设的依赖名举例：

```toml
[dependencies]
taf-aligner = ["1.0.0-r1", "1.0.0-r2"]
```

构建 Flow 启动器会在检查缓存前[同步依赖](flow-dependencies.cn.md#依赖同步)。依赖命令和版本一致时保留原文件；变化时重写 `[dependencies]` 并原子替换 UTF-8 清单，可能移除该节内的注释。
版本含 `-v` 时请先写出唯一匹配的显式声明。详见 [Flow 与依赖](flow-dependencies.cn.md)。

可选的 `[upstream]` 记录原软件，区别于包装项目的 `[repository]` 和 `[package].license`。
以下为虚构示例；实际项目请按原版资料核实仓库、版本、许可与引用信息。

```toml
[upstream]
name = "Example Tool"
type = "github"
url = "https://github.com/example/example-tool"
repository = "example/example-tool"
version = "0.1.0"
license = "MIT"
```

## 推荐开发流程

以下为虚构项目。实际开发时请换成自己的仓库和镜像，详见 [App 开发者指南](app-developer-guide.cn.md)
和 [项目元数据规范](taffish-toml-spec.cn.md)。

```sh
taf new my-tool --tool --docker
cd my-tool
```

编辑：

```text
taffish.toml
src/main.taf
docs/help.md
docs/interface.cwl
README.md
LICENSE
release.md
docker/Dockerfile
```

先替换默认的 `[smoke]` 占位。下例假设包装命令将参数转发给支持 `--help` 的工具。在本地检查项目：

```sh
taf check
```

`taf check` 校验 smoke 元数据，不会运行 smoke 命令。

这个用 `--docker` 创建的项目同时声明了镜像和 Dockerfile。用试运行时的后端构建镜像。如果[复用已有镜像](container-apps.cn.md#本地测试)且未声明 Dockerfile，跳过这条命令，直接用已有镜像试运行：

```sh
taf build --image --backend docker
```

本地试运行：

```sh
taf run --backend docker -- --help
```

构建：

```sh
taf build
```

声明了 Dockerfile 的项目也可以用下面一条命令替代上述两次构建，同时生成镜像和启动器：

```sh
taf build --all --backend docker
```

用构建出的版本命令实测帮助、参数和输出。`taf check` 允许旧项目缺少描述或保留有效模板；
`taf publish` 即使只发标签或预演，也要求有效的 `ready` 描述，且实际发布提交必须包含它。
使用英文 UTF-8 JSON、精确的 `help-v1` 和含 `-rN` 的完整身份，每个包装版首份正式描述从修订 1 开始。
允许明确标注部分覆盖。见 [App Interface](app-interfaces.cn.md)。

若项目位于其他 Git 仓库内，发布前须在 `taffish.toml` 所在目录建立独立工作树。
`--release` 使用 `release.md` 首行作提交摘要、全文作发布说明。默认发布源码，`--build` 可选。
以下预演会核对 Git 和远端状态，不构建、不发布：

```sh
taf publish --release --build --dry-run
```

如果是预发布、保留现有 Latest 的维护版，或只打 tag 而不创建 GitHub Release，
预演时就应选用对应的选项。确认后才将 `--dry-run` 换为 `--yes`。详见 [App 开发者指南](app-developer-guide.cn.md)。

发布 `v0.1.0-r1` 这样的标签不等于已能从 Hub 安装。该版本通过索引检查并被收录后，
用户才可以运行 `taf update` 并安装这个确切版本。

## Tool 与 Flow 的区别

### Tool app

Tool app 通常包装一个具体软件，例如 BLAST、BWA、CD-HIT。它的特点是：

- 通常使用 `<taf-app:shell>` 或 `<taf-app:container:...>`。
- 通常 `pipe = true`。
- 通常 `command_mode = true`。
- 用户安装后得到一个版本化命令。

### Flow app

Flow app 通常组合多个 taf app，描述一个分析流程。它的特点是：

- 通常使用 `<taffish>` 标签。
- 可以通过 `[[taf: ...]]` 调用其他 taf app。
- 在 `[dependencies]` 中声明依赖。公开参数槽与子工具的对应关系见 [Flow 开发者指南](taf-flow-developer-guide.cn.md)。
- 通常 `pipe = false`。
- 通常 `command_mode = false`。

## 当前边界

需要明确几件事：

- TAFFISH 不是通用编程语言，它是一种“编译到 shell 的 app 描述语言”。
- TAFFISH 不直接替代 Docker、Podman、Apptainer，而是选择和调用它们。
- 官方 Hub 当前通过 `taffish` GitHub 组织发布，不是开放自助发布平台。
- TAFFISH Hub 不负责构建每个 app 的镜像；镜像构建由各 app 仓库自己的 GitHub Actions 完成。
- 运行时镜像配置可以重写 index 和 app 仓库访问路径，但不会自动镜像容器 registry。
- 公开的 `taffish/taffish` 仓库现在是本地 CLI/编译器开源源码仓库；本 docs 仓库继续聚焦用户、app 作者、Hub 和 index 文档。
