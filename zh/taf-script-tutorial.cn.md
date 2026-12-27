# TAF 脚本教程

[English](../en/taf-script-tutorial.en.md) | [中文](taf-script-tutorial.cn.md)

先用两行脚本看看 TAFFISH 生成的 Shell。编译前几个例子只需 `taffish` 命令。你还可以在执行前[练习定位并修正一次缺参错误](#diagnose)。

## 目录

- [基本模型](#基本模型)
- [最小脚本](#最小脚本)
- [`ARGS` 与 `RUN`](#args-与-run)
- [必需参数](#必需参数)
- [默认值与 flag](#默认值与-flag)
- [位置参数](#位置参数)
- [参数引用](#参数引用)
- [块参数](#块参数)
- [内置参数](#内置参数)
- [容器标签](#容器标签)
- [Tool app wrapper：终端、Flow 与 MCP](#wrapper-calls)
- [带依赖的 Flow app](#带依赖的-flow-app)
- [帮助文本](#帮助文本)
- [检查、运行、构建](#检查运行构建)
- [常见模式](#常见模式)

## 基本模型

`.taf` 文件接近 shell，但多了一层很小的结构：

- `ARGS` 声明用户可传入的参数。
- `RUN` 里写接近 shell 的命令。
- `::name::` 插入解析后的参数。
- `<container:...>` 通过容器后端运行命令。
- `<taffish>` 让 flow 可以用 `[[taf: ...]]` 调用其他 TAFFISH app。

TAFFISH 会把这些内容编译成 shell。`taf run` 运行编译后的 shell。`taf build`
把项目冻结成版本化命令 wrapper。

## 最小脚本

创建 `hello.taf`：

```taf
<shell>
echo "hello from TAFFISH"
```

编译它：

```sh
taffish hello.taf
```

将这段脚本放入项目的 `[package].main` 指定的主文件（默认 `src/main.taf`）后，可在项目中运行它。

```sh
taf run
```

如果第一条有效行是 `<shell>` 这样的子标签，TAFFISH 会自动补上 `RUN`。

## `ARGS` 与 `RUN`

用 `ARGS` 定义参数，在 `RUN` 中引用。将 `RUN` 和 `<shell>` 分行写，块末无需闭合标签。

```taf
ARGS
<(--/-n)name>
  world

RUN
<shell>
echo "hello, ::name::"
```

保存为 `greeting.taf`，预览生成的 `echo "hello, Alice"`。如已将这段代码放进项目入口，再用 `taf run -- --name Alice` 执行。

```sh
taffish greeting.taf --name Alice
```

`<(--/-n)name>` 下面的正文是默认值。用户传入参数时会覆盖默认值。

## 必需参数

用 `!` 前缀声明必需参数：

```taf
ARGS
<!(--/-i)input>
<(--/-o)output>
  result.txt

RUN
<shell>
my-tool --input ::input:: --output ::output::
```

这表示：

```text
--input / -i     必需
--output / -o    可选，默认 result.txt
```

## 默认值与 flag

在 `ARGS` 中给 `threads` 设置默认值 4，在使用位置用 `?` 声明 `verbose` 开关。

```taf
ARGS
<(--/-t)threads>
  4

RUN
<shell>
echo "threads: ::threads::"
echo "verbose: ::(--/-v)verbose?::"
```

编译两次，第二次加上 `--verbose`。观察生成的 `echo` 行，省略开关时值为空，提供时值非空。写分支时可检查是否为空。

## 位置参数

TAF 用 `::$1::`、`::$2::` 读取必给的位置参数；单独写 `$1` 则留给生成后的 shell。位置编号连续，从 1 或 0 开始；若出现 `::$0::`，它读取第一项，`::$1::` 读取第二项。

```taf
RUN
<shell>
echo "input: ::$1::"
echo "output: ::$2::"
```

<a id="diagnose"></a>

### 定位缺少的参数

把上面四行原样保存为 `positions.taf`。先只给输入文件名，观察编译器怎样报告错误。

```sh
taffish positions.taf "one file"
```

TAFFISH 0.13.2 提示缺少 `$2`，并指向第 4 行第 15 列的 `::$2::`。保留源码中的占位符，在命令行补上第二个参数，也就是输出文件名。

```sh
taffish positions.taf "one file" "two files"
```

检查生成的 Shell 是否包含 `echo "output: two files"`。源码中的引号保留文件名中的空格。标量会直接插入 Shell 文本，其他特殊字符仍需单独核对。这两次调用都只编译示例。

位置参数无需在 `ARGS` 中声明，也没有默认值。若输出文件名需要默认值，可以改用命名选项。

```taf
ARGS
<(--/-o)output>
  result.txt

RUN
<shell>
echo "input: ::$1::"
echo "output: ::output::"
```

公开 app 命令通常用命名参数更清楚，但位置参数适合小型 wrapper。

## 参数引用

在 `RUN` 中使用 `::name::`：

```taf
<shell>
echo "::(--/-s)sample=demo::"
```

在 `ARGS` 默认值正文中，普通引用也优先使用 `::name::`：

```taf
ARGS
<sample>
  SRR000001
<prefix>
  out/::sample::

RUN
<shell>
echo "::prefix::"
```

使用默认值运行时，输出 `out/SRR000001`。

`@name` 和 `@{name}` 也可以用于默认值表达式。当引用后面紧跟字母、数字、
`_` 或 `-` 时，使用 `@{name}` 避免边界歧义：

```taf
ARGS
<sample>
  demo
<prefix>
  out-@{sample}

RUN
<shell>
echo "::prefix::"
```

使用默认值运行时，输出 `out-demo`。

TAFFISH 只解释明确支持的转义形式。大多数反斜杠序列会按普通文本保留。

## 块参数

`(@:)name` 会创建一个块参数。正式 flow 中推荐把它用作某个真实分析步骤的默认空追加参数槽：

```taf
ARGS
<!(--/-q)query>
<(--/-d)db>
  nt
<(--/-f)outfmt>
  6

<(@:)blast-step>

RUN
<taffish>
[[taf: taf-blast-v2.17.0-r1 blastn -query ::query:: -db ::db:: -outfmt ::outfmt:: ::(@:)blast-step::]]
```

这样可以让 flow 主逻辑保持清楚：`query`、`db`、`outfmt` 是 flow 管理的稳定参数，
`::(@:)blast-step::` 默认展开为空，只在用户显式传入 `@blast-step: ... @:` 时追加本次
运行需要的 BLAST 原生参数。

## 内置参数

常见内置参数：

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

薄 tool wrapper 常把原始参数作为 **shell 文本**插入：

```taf
<taf-app:container:ghcr.io/taffish/augustus:3.5.0-r1>
augustus ::*ARGV*::
```

不同替换形式不都等于 argv 数组。普通 `::input::` 插入原样文本；调用者传入的参数块 `::(@:)step::` 对每个 token 分别编码，应放在参数列表位置，**不要给整块再套引号**。而 `::*ARGV*::` 和 `<taf-app:...>` 自动命令模式都用空格拼接文本。即使调用者给文件名加了引号，也不能保证下一层 shell 仍把它识别成一个参数。

可以在声明了 `<(@:)step>` 的脚本的 shell 块中写 `set -- ::(@:)step::`，下一行写 `printf 'argc=%s\n' "$#"`。传入 `@step: 'sample A.fa' ''` 应得到两个参数：一个带空格的文件名和一个空串。还要用真实 wrapper 复测空格、空串及字面 shell 特殊字符；子步骤若重新拼接文本，父层保住的边界也会丢失。不要用 `eval` 恢复参数。

## 容器标签

泛化容器后端：

```taf
<container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --help
```

app 层容器 wrapper：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

编译时，泛化容器标签会变成 Docker、Podman 或 Apptainer 之类的后端命令。用简化的
Podman 形式展示转交 `--help` 的例子（示意镜像）：

```sh
podman run --rm -i \
  -w "$PWD" \
  -v "$HOME:$HOME" \
  -v "$PWD:$PWD" \
  ghcr.io/taffish/my-tool:0.1.0-r1 \
  my-tool --help
```

这种自动工作目录挂载是本地输入输出路径能够自然工作的原因。它也意味着容器化 app
应该从项目目录或数据目录运行，不要从 `/usr/bin` 这类宿主机系统目录运行，因为挂载
可能遮住镜像自己的 `/usr/bin`。

若主文件使用上面的 `my-tool ::*ARGV*::`，且已有可用镜像，可任选一个后端试运行上游帮助：

```sh
taf run --backend docker -- --help
taf run --backend podman -- --help
taf run --backend apptainer -- --help
```

对于已经安装好的 `taf-*` 命令，或者直接使用 `taffish` 编译时，可以设置
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker`，在运行时强制通用
`<container:...>` 标签使用指定后端：

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile --help
```

只有候选含 `container` 的标签受此设置影响。混合标签与多层 Flow 见[选择后端](container-apps.cn.md#backend-selection)。

对于 app 自身的 backend runtime 需求，使用结构化容器参数：

```taf
<taf-app:container:ghcr.io/taffish/my-gpu-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-gpu-tool ::*ARGV*::
```

当 app 实现本身需要这些参数时，应使用这种方式。`TAFFISH_DOCKER_RUN_ARGS`、
`TAFFISH_PODMAN_RUN_ARGS` 或 `TAFFISH_APPTAINER_RUN_ARGS` 用于本地单次策略，例如在某台机器上强制
`--platform linux/amd64`。

仅当项目在 `[container]` 中声明了 `image` 和指向现有文件的 `dockerfile` 时，才能用 `taf build --image` 单独构建镜像。以下命令任选一条：

```sh
taf build --image --backend docker
taf build --image --backend podman
```

本地运行时选择构建镜像所用的后端。用 `taf new my-tool --tool --image ghcr.io/taffish/my-tool:0.1.0-r1` 复用已有镜像时，脚手架不生成 Dockerfile。确认后端能够使用该镜像，再用普通 `taf build` 构建启动器。

<a id="wrapper-calls"></a>

## Tool app wrapper

先用 `taf which taf-my-tool` 核对安装的启动器，再读该版的 `--help`。假设 `taf-my-tool` 指向示例版本 `taf-my-tool-v0.1.0-r1`，默认运行 `my-tool`：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

**先看谁处理选项。** 直接运行时，开头的 `--` 只结束启动器的选项解析，不会强制使用默认程序。`<taf-app:...>` 检查剩余第一项：去掉首尾空格和制表符后非空且不以 `-` 开头，就用所有实参拼成命令，替换默认正文。

| 终端输入 | 本例行为 |
| --- | --- |
| `taf-my-tool --version` | 显示包装版本。 |
| `taf-my-tool -- --version` | 使用默认正文，运行 `my-tool --version`。 |
| `taf-my-tool -- my-tool report` | 运行 `my-tool report`。这里的启动器分隔符可省略。 |
| `taf-my-tool -- report` | 尝试运行名为 `report` 的程序。传子命令或位置参数时要先写程序名。 |
| `taf-my-tool helper-command --help` | 调用同一镜像内的独立程序 `helper-command`。 |

**把同一条命令移到 Flow 或 MCP。** 假设 `my-tool report` 接受一个标题，目标是让程序收到一个完整的 `A (B)`。以下只讨论这个拼接 Shell 文本的简单入口。

| 入口 | 写法 |
| --- | --- |
| 终端预览 | `taf-my-tool --compile my-tool report --title "'A (B)'"` |
| Flow 的 `<taffish>` 块 | `[[taf: taf-my-tool-v0.1.0-r1 my-tool report --title "'A (B)'" ]]` |
| MCP 原始预览 `taffish_compile_app_invocation` | `target` 为 `taf-my-tool-v0.1.0-r1`，`args` 为 `["my-tool","report","--title","'A (B)'"]`。 |
| MCP 规划 `taffish_plan_invocation` | 若描述已声明该字段及编码，`values` 中写原值 `{"title":"A (B)"}`。 |

内联调用会自动补入 `--compile`。不要把启动器的 `--` 搬进内联调用、`--compile` 之后或 MCP 的 `args`；例如 `taf-my-tool --compile -- my-tool report` 会生成 `my-tool -- my-tool report`。上游程序自己需要的 `--` 仍保留在原位，如 `my-tool report -- x`。项目命令 `taf compile -- ...` 中的 `--` 则由 `taf` 处理。

调用端 Shell 去掉外层双引号，留下两枚单引号。生成的 `my-tool report --title 'A (B)'` 中，单引号让下一层 Shell 把标题当作一个值。仅写 `"A (B)"` 会丢掉这层保护，括号可能报错，普通空格则可能悄悄拆分参数。不要把这套引号套用到逐项编码的参数块或普通 argv。含撇号、变量或命令替换的输入要另行检查。

预览不验证上游选项，也不运行工具。核对接收端的参数个数、顺序和原值。含分号的命令可能改用 heredoc；外层 `sh -n` 通过后，还要检查宿主展开后实际交给 Bash 的正文（`bash -n`）。复杂表达式宜放进已检查的脚本。容器直接执行简单命令时，`exec` 等 Shell 内建命令可能被当成程序名。

## 带依赖的 Flow app

flow app 调用精确 app 版本：

```taf
ARGS
<!(--/-i)input>
<(--/-o)outdir>
  qc

RUN
<taffish>
mkdir -p ::outdir:: || exit 1
[[taf: taf-fastqc-v0.12.1-r1 fastqc ::input:: --outdir ::outdir::]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc --outdir ::outdir::/multiqc ::outdir::]]
```

上例使用简单路径。`|| exit 1` 写在 `]]` 外，由父流程处理失败。创建目录或 FastQC 失败时，流程会立即停止。MultiQC 是最后一步，它的退出状态会传给调用者。

在 `taffish.toml` 中声明这两项依赖。

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

如果一个 flow 需要同一个 app 的多个版本：

```toml
[dependencies]
taf-x = ["0.1.0-r1", "0.1.0-r2"]
```

数组列出的版本都需要安装。

**单独练习管道。** 把下面的例子保存为 `pipeline.taf`。两个启动器都是占位符，只需预览。每个内联调用写在同一行，管道和重定向写在调用外。

```taf
RUN
<taffish>
[[taf: taf-one-v1.0.0-r1 ]] < "::$1::" | [[taf: taf-two-v2.0.0-r1 ]] > "::$2::"
```

```sh
taffish pipeline.taf "one file" "two files"
```

查看生成脚本的末行。第一步从 `"one file"` 读取，第二步的输出指向 `"two files"`。如果在第二个调用后再加 `< other`，第二步将改从 `other` 读取。编译预览只说明 shell 的写法。运行前还要核实依赖和文件覆盖风险，详见[检查步骤](flow-dependencies.cn.md#通过-mcp-查看步骤)。

## 帮助文本

在 `docs/help.md` 中用纯文本说明 app 的用法，确保不渲染 Markdown 也能读懂。构建后，启动器的 `--help` 直接显示快照中的这份帮助，不运行上游程序。`taf run --help` 显示的则是 `taf run` 自身的用法。

## 检查、运行、构建

以下示例使用 `my-tool` 项目（`0.1.0-r1`）。请将示意镜像和命令替换为实际值，用上面的薄 wrapper 替换主文件中的示例 `echo`，并填好 `[smoke]`。在项目根目录检查并构建启动器：

```sh
taf check
taf build
```

`taf build` 不构建镜像，也不安装命令。如果项目声明了镜像和 Dockerfile，且需要同时构建镜像和启动器，可将第二行换成 `taf build --all --backend docker`。生成的启动器与冻结快照分别位于：

```text
target/taf-my-tool-v0.1.0-r1
target/.taf-my-tool-v0.1.0-r1/
```

修改主文件或帮助后，重新运行 `taf build` 才能让启动器使用新内容。

## 常见模式

**转发上游选项。** 沿用上面的薄 wrapper：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

第一行显示包装帮助，第二行只预览传入 `--help` 后生成的 shell。确认 Docker 可用且有权使用对应镜像后，最后两行分别从当前项目和冻结快照运行 `my-tool --help`。

```sh
target/taf-my-tool-v0.1.0-r1 --help
target/taf-my-tool-v0.1.0-r1 --compile --help
taf run --backend docker -- --help
TAFFISH_CONTAINER_BACKEND=docker target/taf-my-tool-v0.1.0-r1 -- --help
```

**提供固定选项。** 将主文件替换成下面的脚本。它要求 `--input`，不再转发 `::*ARGV*::`。`--` 只把后面的参数交给脚本，单传 `-- --help` 不能满足必需参数，也不会显示上游帮助。

```taf
ARGS
<!(--/-i)input>
<(--/-o)output>
  result.txt
<(--/-t)threads>
  4

RUN
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --input ::input:: --output ::output:: --threads ::threads::
```

先预览当前项目，再重新构建并对照启动器的预览。两次都应看到 `--output result.txt --threads 4`：

```sh
taf check
taf compile -- --input sample.fa
taf build
target/taf-my-tool-v0.1.0-r1 --compile --input sample.fa
```

准备好 `sample.fa`，确认 `result.txt` 和 `another.txt` 不会覆盖已有文件后，再分别试运行：

```sh
taf run --backend docker -- --input sample.fa
TAFFISH_CONTAINER_BACKEND=docker target/taf-my-tool-v0.1.0-r1 -- --input sample.fa --output another.txt
```
