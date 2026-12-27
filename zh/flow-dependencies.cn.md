# Flow 与依赖指南

[English](../en/flow-dependencies.en.md) | [中文](flow-dependencies.cn.md)

Flow 的 `[[taf: ...]]` 指出某一步调用哪个命令，`[dependencies]` 则告诉安装器要准备哪个版本。本页用 TAFFISH 0.13.2 演示如何核对二者。输出目录、报告和交付要求见 [Flow 开发者指南](taf-flow-developer-guide.cn.md)。 嵌套步骤的后端选择见[后端优先级](container-apps.cn.md#backend-selection)。

## 目录

- [Flow 的角色](#flow-的角色)
- [基本写法](#基本写法)
- [`[[taf: ...]]`](#taf-)
- [`@:` 参数块](#-参数块)
- [依赖声明](#依赖声明)
- [多版本依赖](#多版本依赖)
- [依赖同步](#依赖同步)
- [安装行为](#安装行为)
- [通过 MCP 查看步骤](#通过-mcp-查看步骤)
- [设计建议](#设计建议)
- [常见错误](#常见错误)

## Flow 的角色

Tool app 负责包装一个具体工具。Flow app 负责把多个 tool app 或 flow app 组合成流程。

Flow 适合：

- QC 流程。
- 比对流程。
- 组装流程。
- 注释流程。
- 多步骤生信分析 pipeline。

Flow 不适合：

- 包装单个上游工具。
- 把大量难以维护的 shell 逻辑堆在一起。
- 隐式依赖没有声明的外部命令。

## 基本写法

以下是 Core 的虚构计数器示例，只练习静态检查和编译，不需要安装或运行子 App。用空白练习目录开始：

```sh
taf new counter-flow --flow --version 0.1.0
cd counter-flow
```

把 `counter-flow` 内的 `src/main.taf` 改成：

```taf
ARGS
<(@:)count>
RUN
<taffish>
[[taf: taf-contract-demo-v0.1.0-r1 --count 3 ::(@:)count:: ]]
```

在 `taffish.toml` 末尾加入这一节；已有同名节就合并，不要重复建节：

```toml
[dependencies]
taf-contract-demo = "0.1.0-r1"
```

在项目根运行以下命令。后两条只显示 shell 文本，不把它交给 shell 执行：

```sh
taf check
taffish src/main.taf
taffish src/main.taf @count: --quiet @:
```

对照两次输出。第一份应包含 `taf-contract-demo-v0.1.0-r1 --compile --count 3`，第二份在 `3` 后追加 `--quiet`。固定参数由父流程提供，可选块只在传入时增加参数。这个例子不验证子工具是否存在、重复 `--count` 时谁优先，也不代表项目可以发布。

再试 `taffish src/main.taf @count: 'sample A' '' @:`。子启动器的编译行应含 `--count 3 'sample A' ''`，最后两项分别是含空格的值和空串。它们能否原样到达最终工具，还要看[子启动器如何转发](taf-script-tutorial.cn.md#wrapper-calls)。

## `[[taf: ...]]`

语法：

```text
[[taf: taf-command args...]]
```

从 TAFFISH 0.11.0 起，内联分隔符必须写在**源码**里，不能靠参数值拼出调用。值中包含 `]]` 或 `[[taf:` 不会截断或创建调用。完整源码注释行不扫描；代码行末尾的 shell 注释不在此例。`taf check` 和 `taf build` 静态发现依赖，不执行调用。这是解析规则，不是 shell 转义；见[参数示例](taf-script-tutorial.cn.md#内置参数)。

推荐使用 exact versioned command：

```taf
[[taf: taf-fastqc-v0.12.1-r1 fastqc sample.fq]]
```

也可以在开发期写基础 command：

```taf
[[taf: taf-fastqc fastqc sample.fq]]
```

但正式发布的 flow 推荐固定版本。固定版本可以保证：

- index 能明确记录依赖。
- 用户安装时能安装正确版本。
- 未来上游 app 更新不会悄悄改变 flow 行为。

`[[taf: ...]]` 应写在真正执行该工具的位置。推荐心智模型是：先把 flow 写成普通
shell 脚本，再把核心生信命令那一行替换成 `[[taf: taf-xxx-vA.B.C-rN ...]]`。

例如：

```taf
export bam flagstat log
if [[taf: taf-samtools-v1.23.1-r1 samtools flagstat '"$bam"' ]] </dev/null > "$flagstat" 2> "$log"; then
    :
else
    echo "samtools flagstat failed; see $log" >&2
    exit 1
fi
```

循环中也应该在循环体的实际步骤处调用：

```taf
export bam mapq
while IFS="$(printf '\t')" read -r sample_id bam || [ -n "$sample_id" ]; do
    [[taf: taf-rseqc-v5.0.4-r2 bam_stat.py -i '"$bam"' -q '"$mapq"' ]] \
        </dev/null \
        > "$outdir/03_results/rseqc/$sample_id.bam_stat.txt" \
        2>> "$outdir/01_logs/steps/03_rseqc.log" || exit 1
done < "$outdir/00_inputs/bam_files.tsv"
```

不要把所有 `[[taf: ...]]` 集中放在文件开头的 `if false`、dummy block 或“依赖声明区”中，
再通过 `taffish_step_*`、`*_STEP`、`TAF_CMD` 或裸 `taf-xxx-v...` wrapper 间接运行。
这种写法虽然可能让编译器看到依赖，但会让 flow 源码的真实执行路径不清楚，也容易绕过
依赖审计。

正式 flow 中，除少量 shell/coreutils 通用命令外，任何需要用户额外安装的生信、统计、
绘图、数据库、模型或其他领域工具，都应先作为 taf app 版本化，再通过真实 call site 的
`[[taf: ...]]` 调用。也就是说，flow 源码里应该能直接看到“这个步骤调用哪个 taf app、
哪个版本、传递哪些参数”，而不是只在文档、`commands.sh` 或某个变量中间接出现。

运行生成的 Flow 时，每个块先编译内联调用，再执行块正文。上例的子入口会拼接 Shell 文本，`'"$bam"'` 把 `"$bam"` 留给子脚本执行时展开；只写 `"$bam"` 会提前读值，拿不到循环内刚读入的路径。运行步骤前要 `export` 相应变量。
在 `while read ... < file` 循环中，taf 调用通常要接 `</dev/null`，避免底层工具或容器
入口读取 stdin 时消耗循环输入。

如果底层工具需要动态长度参数列表，优先用少量显式分支保持 `[[taf: ...]]` 参数固定可读。
确实只能运行时决定参数数目时，可在 `<outdir>/02_intermediate/` 生成包含具体参数的
helper script，再在真实 call site 用相应 taf 依赖执行，例如：

```taf
export script
[[taf: taf-tool-vX-rY sh '"$script"' ]] </dev/null
```

这仍然保持依赖调用可审计，`commands.sh` 只记录 provenance。
`commands.sh` 中可以另外记录便于审计和复现的命令文本，但实际执行入口仍应是源码
call site 处的 `[[taf: ...]]`。

## `@:` 参数块

Flow 经常需要把“面向用户的领域参数”和“底层工具的原生参数”连接起来。`(@:)` 块参数就是为这个场景准备的。

下例只演示参数位置。假设输入和输出目录名已经过检查，不含空格或 shell 特殊字符，输出目录为本次专用。真实项目还要验证路径和覆盖策略。

```taf
ARGS
<!(--/-i)input>
<!(--/-o)outdir>
<(--/-t)threads>
  4

<(@:)fastqc-step>

RUN
<taffish>
mkdir -p ::outdir:: || exit 1
[[taf: taf-fastqc-v0.12.1-r1 fastqc --threads ::threads:: --outdir ::outdir:: ::input:: ::(@:)fastqc-step::]]
```

`(@:)fastqc-step` 会创建一个名为 `fastqc-step` 的 step 参数槽。对正式 flow 来说，
这个槽默认应为空：`threads`、`outdir`、`input` 这类 flow 自己管理的稳定参数直接写在
命令本体中，`::(@:)fastqc-step::` 只用于用户显式追加本次运行需要的底层 FastQC 原生参数。

- `threads` 暴露为 flow 顶层常用参数。
- `outdir` 和 `input` 属于 flow-managed 契约。
- `fastqc-step` 是高级用户的追加参数入口，只有用户传入 `@fastqc-step: ... @:` 时才展开。

在 `ARGS` 正文里，普通参数引用优先使用 `::name::`。`@name` 和 `@{name}` 也可用，但更适合默认值拼接，例如 `::(--/-p)prefix=out-@{input}::`。

这种方式适合 flow：

- 把稳定、常用、影响结果解释的参数作为 flow 顶层领域参数。
- 在 `RUN` 中明确写出上游命令和 flow-managed 参数。
- 避免把每个底层工具参数都提升成 flow 顶层概念。
- 在不破坏主流程结构的情况下给用户提供扩展能力。

如果一个 flow 有多个步骤，可以为每个步骤准备一个块参数，例如 `fastqc-step`、`align-step`、`call-variants-step`。一个块参数最好只对应一个步骤，不要混入其他步骤的参数。

对正式 flow，推荐把这条规则提升为默认规范：每个会影响分析结果、资源占用或主要报告内容的
真实 `[[taf: ...]]` call site，都应有一个唯一、语义清楚的 `(@:)<step-name>` 参数块，并在
调用点使用 `::(@:)<step-name>::`。版本探针、dependency anchor、极轻量存在性检查等不承载
真实分析语义的调用可以例外。

同一个 taf app 在同一 flow 中多次调用时，也应按 call site 拆分参数块名称。例如同一个
`taf-salmon` 可以有 `salmon-index-step`、`salmon-quant-pe-step` 和
`salmon-quant-se-step`。不要用一个宽泛的 `salmon-step` 或 `extra-step` 同时控制多种
语义不同的调用。

`@:` 参数块是高级用户传递底层工具原生参数的入口，不应该成为普通运行路径的必需条件。
`::(@:)<step-name>::` 默认展开必须为空；不要在 flow 源码、模板、shell 变量或 helper
script 中给它预填默认参数。flow 固有的默认工具参数应直接写在命令本体中，并作为正常
行为文档化。不传任何 `@step:` 参数时，flow 仍应能用领域级参数和常用参数跑通标准路径，
并产出结果、报告和 provenance。用户实际传入的 step 参数也应记录到 `commands.sh`、
`run.manifest.json` 或等价 provenance 中。

如果某个步骤必须通过 helper script 间接运行底层工具，`::(@:)<step-name>::` 应体现在
helper script 生成的真实工具命令中，而不是只追加到 `sh "$script"` 后面；否则用户传入的
底层参数可能并没有真正作用到目标工具。

## 依赖声明

在 `taffish.toml` 里，键是**不加引号、不带版本的命令名**，值是带双引号的完整版本。Core 读取的是受限 TOML 子集，`"taf-fastqc"` 的引号会成为键的一部分，不能通过 `taf-` 前缀检查。不要把 Index 的 JSON 键原样粘进 TOML。

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

- `taf-fastqc = "0.12.1-r1"` 对应 `taf-fastqc-v0.12.1-r1`。`-v` 是连接符。版本本身若以 `v` 开头，要保留它：`taf-demo = "v0.1.0-r1"` 对应 `taf-demo-vv0.1.0-r1`。
- 若版本含 `-v`，先声明再构建。例如 `taf-demo-v1-v2-r1` 要表示 `taf-demo` 的 `1-v2-r1`，先写 `taf-demo = "1-v2-r1"`。再声明 `taf-demo-v1 = "2-r1"` 会造成歧义，检查和构建都会停止。只留符合实际身份的一项。
- 开发时可以使用 `"latest"`。它不锁定版本；正式 Flow 同时固定源码调用和清单，不能只把裸命令旁的声明改成精确版本。

## 多版本依赖

同一个 flow 可以依赖同一个 app 的多个版本：

```taf
<taffish>
[[taf: taf-align-v2.0.0-r1 align old.fq]] || exit 1
[[taf: taf-align-v2.1.0-r1 align new.fq]]
```

对应：

```toml
[dependencies]
taf-align = ["2.0.0-r1", "2.1.0-r1"]
```

注意：这表示两个版本都需要安装，不是“任选一个版本”。

<a id="mixed-calls"></a>

### 对比固定版本和默认版本

开发时，你可能想对照某个发行版与当前默认命令。可以在测试用 Flow 的主文件中写入下面两行调用。

```taf
<taffish>
[[taf: taf-fastqc-v0.12.1-r1 fastqc --version]] || exit 1
[[taf: taf-fastqc fastqc --version]]
```

这里把 `fastqc --version` 交给工具。内联调用会自动补入 `--compile`，不要额外添加启动器的 `--`，否则它也会成为子脚本的实参。请在 `taffish.toml` 中明确列出这两种选择。

```toml
[dependencies]
taf-fastqc = ["0.12.1-r1", "latest"]
```

从 0.13.1 起，混用时可以保留显式声明的 `latest`。按下一节的步骤构建两次，检查两个值都还在。即使交换调用顺序，结果也一样。两条命令可能指向同一版。依赖声明指导安装，生成的 Shell 仍按源码中的命令名调用。复跑指定版本时，请在每个调用点写出完整的启动器名，并核对 `PATH` 实际选中的程序。

## 依赖同步

`taf check` 从 `[package].main` 指定的主文件（默认 `src/main.taf`）中静态识别 `<taffish>` 块里的内联调用。它能报告未声明的依赖或精确版本不匹配，不替你改清单。先确认调用点和版本正确。

**构建会写文件。** 在保存好原清单后，运行：

```sh
taf build
taf check
```

构建 Flow 启动器时，先同步 `[dependencies]`，再查缓存。从 0.13.2 起：

- 依赖命令和对应版本一致时，`taf build` 保留原文件及注释。
- 有变化时，构建程序重新生成该节，把 UTF-8 临时文件写在同一目录，保留权限位，再原子替换 `taffish.toml`。过时条目和节内注释可能被移除，即使启动器显示 `up_to_date` 也要检查差异。

主文件中没有可识别的调用时，手写声明也可能被移除。不要用虚假调用保留它。旧版 Linux/LispWorks 构建写回非 ASCII 文本时可能截断文件，使用旧版重建前先备份；若已损坏，从可靠副本恢复。

## 安装行为

公开索引安装会先解析并安装所选 Flow 版本的依赖，再安装 Flow。数组中每一版都需要。用已收录的版本查看计划，例如：

```sh
taf install --dry-run bam-qc-flow 0.2.0-r1
```

预览不安装，也不验证实际执行。`taf install --from .` 安装本地项目时不使用公开索引，也不代装依赖。运行前用 `taf which` 逐个核对完整版本与范围。

## 通过 MCP 查看步骤

在[只读连接](taffish-mcp.cn.md)中，用 `taffish_get_help` 查询 `topic=flow`、`section=Quick start`。用 `taffish_compile_source` 预览草稿时，把示例参数作为 `args` 字符串数组传入，省去命令名。缺少必填位置参数时，查看 `error.message` 和可用的 `error.hint`。

**从源码定位步骤。** 向 `taffish_summarize_file` 传入主文件的 `path`，或用 `taffish_summarize_source` 读取源码。先查 `flow.issues`，再按源码顺序看 `flow.steps`。加上 `step=1` 可以查第一个调用的子帮助。内联调用在外层正文执行前编译，实际执行顺序由 shell 控制。

**核对数据去向。** 先接管道，再从左到右处理 `redirects`。在 `a | b < file > log 2>&1` 中，`b` 从 `file` 读取，打开 `log` 时可能截断旧内容，随后把自己的标准输出和标准错误都写入该文件。即使 `a` 的 `streams.stdout` 仍指向管道，也不能据此认定 `b` 收到了数据。

跨行管道、heredoc 正文或动态参数块可能使步骤显示 `shell=partial`、`streams=null`。即使 `flow.issues` 为空，流向仍可能未知。检查生成的 shell 和所有重定向，再用真实运行结果核实。

**分清两种子帮助查询。**

- 查源码步骤时，先读 `flow.child.status`。上面的计数器练习未安装子 App 时会返回 `unavailable`。有 `flow.child.help_query` 时，用它调用 `taffish_get_app_interface`。若 `classic` 连接为本次步骤查询指定了 `userHome` 或 `systemHome`，后续查帮助须连接使用同一安装目录的服务。
- 查已安装 Flow 的公开参数块时，在 `taffish_get_app_interface` 中沿用父版本的目标、范围、`interfaceSha256` 和 `provenanceSha256`，再指定入口、用法和 `slot`。若 `slotResolution.helpResolved=true`，只用 `slotResolution.helpQuery` 中的参数查子帮助。继续查下一层槽时，再带上上一跳的 `trail`，指定子用法和槽。匹配到帮助后仍须实测参数转交。`dispatch=flow` 仅支持预览。

## 设计建议

建议：

- 每个 flow 专注一个清晰分析任务。
- flow 中的 taf app 调用尽量使用 exact versioned command。
- 对外暴露的参数不要太多，优先保留关键参数。
- 复杂步骤拆成多个 tool app 或子 flow。
- 在 `docs/help.md` 中说明依赖工具和主要版本。
- 对重要中间文件命名保持稳定。
- 发布前用小型示例数据跑通。

避免：

- 在 flow 中直接调用未声明的系统命令。
- 在 flow 中混用大量环境依赖。
- 把依赖数组当作备选版本。
- 依赖未发布或未被 Hub 收录的 app。

## 常见错误

`taf check` 报缺少 dependency：

- 检查 `src/main.taf` 中是否有新的 `[[taf: ...]]`。
- 运行 `taf build` 同步。
- 手动检查 `[dependencies]`。

安装 flow 后运行失败：

- 先运行 `taf which fastqc 0.12.1-r1` 这样的精确查询。
- 确认依赖版本已安装。
- 确认 flow 调用的是 exact versioned command。

依赖版本不一致：

- 检查 `[[taf: taf-x-vA-rB ...]]`。
- 检查 `[dependencies].taf-x`。
- 多版本时确认数组包含所有被调用版本。

想表达“任意一个版本都可以”：

- 当前官方语义不支持 alternatives。
- 依赖数组表示全部需要。
- 如果确实需要 alternatives，应该等待未来 schema 扩展。
