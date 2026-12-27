# TAFFISH Flow 开发者指南

[English](../en/taf-flow-developer-guide.en.md) | [中文](taf-flow-developer-guide.cn.md)

本页介绍如何设计、验证和发布官方 Flow。先用[依赖与步骤练习](flow-dependencies.cn.md#基本写法)核对一个子命令，再设计输入、结果、失败处理和可选参数；交付前逐项复核 [Flow Checklist](taf-flow-curation-checklist.cn.md)。以下示例按 Core 0.13.2 编写。官方 Flow 的报告、目录和测试约定不等于编译器自动检查的规则。

## 1. Flow 是什么

TAFFISH 的根是 command-level reproducibility。taf-tool 负责把一个上游工具封装成可复现命令；taf-flow 负责把多个已经封装好的命令串成一个稳定、透明、可审计的数据路径。

taf-flow 适合做：

- 常见生信任务的一键式起步流程。
- 教学、培训、方法复现和标准 QC。
- 轻量生产流程，尤其是步骤固定、输入输出清楚的流程。
- 一个领域内常用工具组合的参考实现。

taf-flow 不适合假装自己是完整 workflow engine：

- 不追求复杂 DAG 调度、云批量执行、任务级缓存或动态模块替换。
- 不把大量未封装工具藏在一个 flow 镜像里。
- 不把大型数据库、参考基因组或易变在线资源塞进镜像。
- 不承诺替代 Nextflow、Snakemake、Cromwell 等成熟 workflow system。

一个好的 taf-flow 应该让用户清楚知道：输入是什么，做了哪些命令，输出在哪里，版本是什么，失败时看哪里，结果能解释到什么程度。

## 2. 什么时候应该做 flow

建议创建 flow app 的情况：

- 至少包含两个有明确数据衔接关系的 taf-tool。
- 目标问题在生信实践中常见，例如测序质控、比对后 QC、RNA-seq 表达定量、组装质量评估。
- 输入格式和输出结构可以稳定定义。
- 依赖工具已经在 Hub 中存在，或者可以先补齐。
- 可以用小 fixture 跑通一条真实路径。

不建议创建 flow app 的情况：

- 只是给单个工具换一个命令名。
- 需要大量人工交互或图形界面操作。
- 需要实时联网下载关键资源。
- 需要频繁替换核心模块，而这些模块又没有稳定接口。
- 领域实践还没有形成清楚共识，默认流程容易误导用户。

## 3. 标准目录结构

在新的工作目录中创建项目。默认项目目录名是 `example-flow`，启动命令才是 `taf-example-flow`。

```sh
taf new example-flow --flow
```

```text
example-flow/
  taffish.toml
  src/
    main.taf
  docs/
    help.md
    interface.cwl          # TAFFISH 0.13.0+
  README.md
  LICENSE
  .gitignore
  release.md
  target/
    .gitkeep
```

默认 `pipe` 和 `command_mode` 均为 `false`。只调用子 App 时，由各子 App 选择自己的运行环境。父 Flow 无需为此添加 `--docker`。

如果父 Flow 需要构建自己的镜像，创建项目时加 `--docker`。它会增加 `docker/Dockerfile`、容器元数据和 `.github/workflows/build-image.yml`。`--no-actions` 仅省去工作流。**主文件仍以 `<taffish>` 起步。** 在实际使用镜像的步骤写上与 `[container].image` 一致的静态容器标签，并替换 `[smoke]` 占位符。只替换占位符，`taf check` 仍会报告主文件没有使用该镜像。

自行添加 `tests/smoke.sh`、`tests/fixtures/` 和按需编写的 `tests/formal.sh`。生成器不提供分析步骤、测试数据或验收依据。`release.md` 是默认忽略的本地发布说明；`target/` 只跟踪 `.gitkeep`。

`[package].main` 指定 Flow 主入口，默认为 `src/main.taf`。通常由 Flow 提供稳定的领域接口。

```text
taf-ngs-qc-flow-v0.2.0-r1 --sample sample1 --reads1 R1.fq.gz --reads2 R2.fq.gz --outdir qc-out --threads 4
```

`docs/help.md` 会被 `taf-xxx --help` 原样输出到终端，必须写成纯文本命令手册风格。不要使用 Markdown 标题、三反引号代码围栏、Markdown 链接或表格。

## 4. 输出目录规则

官方 flow app 必须使用单一显式输出目录。以下五层树是推荐 baseline：

```text
<outdir>/
  00_inputs/
  01_logs/
  02_intermediate/
  03_results/
  04_reports/
  run.manifest.json
```

所有新生成内容都必须放在 `<outdir>/...` 下面。flow 不应该在当前目录散落日志、临时文件、索引、报告或结果。

推荐规则：

- `--outdir` 应该是必填参数。
- 如果 `<outdir>` 已存在，默认应该拒绝运行。
- 如果支持覆盖，必须使用明确的 `--force`。
- 如果支持续跑，必须使用明确的 `--resume`，并在文档中说明哪些步骤可以复用。
- 临时文件也应该放在 `<outdir>/02_intermediate/` 或 `<outdir>/.tmp/`。
- 读取输入文件和参考文件可以在 `<outdir>` 外，但不能修改它们。

推荐 baseline 输出结构：

```text
<outdir>/
  00_inputs/
    samples.tsv
    input_files.tsv
  01_logs/
    flow.log
    steps/
      01_fastqc.log
      02_trim.log
      03_multiqc.log
  02_intermediate/
    trimmed/
  03_results/
    fastqc/
    alignments/
    counts/
  04_reports/
    multiqc_report.html
    flow_summary.tsv
    methods.txt
    versions.tsv
    commands.sh
  run.manifest.json
```

`04_reports/` 是推荐 baseline 的报告目录。下文用 `<report-dir>` 表示当前 flow 映射后的
权威报告目录；在 baseline 中，`<report-dir>` 就是 `<outdir>/04_reports`。确有需要的
extended profile 可以使用 `<outdir>/05_reports`、`<outdir>/report` 或其他稳定映射，但必须
在 README、输出 schema 和 artifact manifest 中明确记录该映射，并保持输入快照、日志、
中间结果、最终结果、报告和 provenance 分开。同一个 artifact 只能有一个 canonical 路径；
不能让 baseline 路径和 extended 路径同时成为权威副本。

如果 flow 会生成最终 HTML 报告，推荐默认生成 self-contained / standalone HTML：
把主要 CSS、JS、logo、PNG/SVG 图、关键摘要表格和解释文本内嵌到 HTML 中，让用户只拿到
这一个文件也能离线打开并阅读主要结果。完整矩阵、PDF、日志和其他审计产物仍应按输出
schema 保留在 `<outdir>`；报告、MultiQC 原始报告、`commands.sh`、`versions.tsv`、
`methods.txt` 等报告侧产物进入映射后的 `<report-dir>`，`run.manifest.json` 保留在
`<outdir>` 根目录。HTML 中可以链接这些文件，但这些链接应是增强入口，不应是阅读主要
报告内容的必需条件。

图片内嵌必须是可验证的，不只是看起来写了 `data:image` 前缀。主报告里用于阅读的
`<img>` 应使用非空且 MIME 精确的 `data:image/...;base64,...` payload；空 payload 或把
WebP 等核心图片写成 `application/octet-stream` 都应视为报告失败。

新的官方生产 Flow 采用 renderer-first 路径：在真实 `[[taf: ...]]` call site 固定完整不可变
`taffish-report-render` 身份，以结构化 TOML/JSON 原生生成 HTML，不维护项目 finalizer 或私有
HTML/CSS/JavaScript。至少执行 `validate-spec`、strict `lint --json --fail-on-warn`、
`explain --json`、适用时 JSON/TOML 语义 round-trip、`render --validate`、
`inspect-html --json --validate`、`list-assets --json` 和独立 report receipt。旧 shell helper 仅是
legacy/template contract fixture，不是新 Flow 绕过 renderer 的默认路径。

如果需要生成正式报告，推荐基于 TAFFISH 的共享 flow-report 模板契约来做，而不是每个
flow 自己临时设计一套报告。报告可以有领域专属内容，但外壳、语言切换、左侧目录、
dashboard、质量门控、警告与限制、图卡、表格预览、交付文件分组、provenance 和
standalone HTML 规则应尽量保持一致。这样用户在不同 flow 的报告之间切换时，阅读方式、
审计方式和交付文件位置是稳定的。

这里的“基于模板”不是只做一个视觉相似的页面，而是尽量保留模板的硬外壳和组件词汇：
`data-template="taffish-flow-report"`、`.report-shell`、`.report-sidebar`、
`.report-main`、`.brand-link`、`.language-switch`、`.section-nav`、
`.sidebar-external`、`.hero`、`.section` 和 `.report-footer`。真实 TAFFISH logo、
左侧目录、语言切换、外部链接、页脚、配色、间距和卡片组件应来自模板。领域内容可以
扩展正文模块，但不要临场重写侧栏、导航、语言切换或子报告卡片。验收时应检查目录顺序
与正文顺序一致、子目录展开不乱跳、子报告打开按钮按内容宽度显示、长路径和表格名在卡片
内换行、`WARN` 等状态词不被拆成多行。额外的结构检查不能替代渲染器验证、独立报告回执或普通浏览器中的视觉和交互抽查，也不应成为已安装 Flow 的运行依赖。

如果报告中需要提供 MultiQC、FastQC、Qualimap 等工具真实生成的 HTML/QC 子报告，
推荐把原始 HTML bundle 打包进主报告，而不是重新写一个仿制页面。主报告可以用普通
链接或按钮打开子报告，但子报告应在独立本地页面中运行，避免其 CSS/JavaScript 污染
主报告。对 MultiQC 这类包含大量 Plotly/JavaScript 的报告，不推荐默认用顶层 `blob:`
页面或 iframe/srcdoc 打开，因为某些图表初始化逻辑可能在这些环境中表现不同，造成
Salmon 等模块空白。更稳妥的默认方式是：用户点击链接时打开一个空白新页面，再把
已经嵌入主报告的原始 HTML 写入新页面文档。

嵌入子报告不是“把链接藏起来”这么简单。report-flow 应记录每个子报告的来源、原始大小、
嵌入后大小、状态和未能内联的资源；主 HTML 中的 payload JSON 必须能完整解析，不应被
嵌套的 `</script>` 截断。对本来就是单文件的 MultiQC/FastQC 报告，嵌入后的 payload
通常应与原始 HTML 字节一致或 hash 一致。对于真实 MultiQC 这种较大的交互报告，优先做
静态完整性检查，并在需要时用普通浏览器人工抽查；不要把某个自动化浏览器对大页面的点击
失败直接等同于报告本身失败。

如果这些报告会作为公开案例提交到 GitHub Pages 或类似静态文档仓库，还要做仓库级卫生
检查：生成的 HTML 应通过 `git diff --check`；HTML、manifest、commands、provenance
和嵌入子报告索引中不应泄漏维护者本地绝对路径，例如 `/home/...`、`/Users/...` 或临时目录；
公开示例应使用稳定占位符或相对路径。单文件 standalone 报告因为内嵌 QC 子报告而超过
GitHub 推荐的 50 MB 时可以接受，但应是有意识的交付选择；普通 tracked 文件不要接近
GitHub 100 MB 硬限制。接近限制时，应考虑精简公开示例、拆分案例、使用外部 artifact，
或只在主报告中链接完整原始输出。

## 5. 输入设计

flow 可以支持两种输入模型。

简单模式适合单样本或少量参数：

```text
taf-ngs-qc-flow-v0.2.0-r1 --sample sample1 --reads1 sample_R1.fq.gz --reads2 sample_R2.fq.gz --outdir qc-out
```

样本表模式适合多样本：

```text
taf-rnaseq-expression-flow-v0.2.0-r1 --samples samples.tsv --index ref-out/03_results/salmon_index --tx2gene ref-out/03_results/tx2gene.tsv --outdir rnaseq-out
```

样本表建议使用 TSV，并保持字段稳定。例如 paired-end FASTQ：

```text
sample_id	read1	read2	condition
S1	data/S1_R1.fq.gz	data/S1_R2.fq.gz	control
S2	data/S2_R1.fq.gz	data/S2_R2.fq.gz	treatment
```

输入检查至少应覆盖：

- 必填参数是否存在。
- 文件是否存在且可读。
- 样本名是否为空、重复或包含危险字符。
- paired-end 文件是否成对。
- 样本表列名是否符合文档。
- 相对路径如何解释。

推荐规则：样本表中的相对路径按样本表所在目录解释，而不是按运行目录解释。这样用户移动项目目录时更不容易出错。

## 6. 参考文件和数据库

参考基因组、注释文件、索引、数据库和模型通常不应该打进 flow 镜像。它们应该通过参数传入。

常见参数形式：

```text
--reference genome.fa
--gtf genes.gtf
--index star-index/
--database kraken2-db/
```

文档必须说明：

- 每个参考资源的来源和格式要求。
- 是否需要预先建索引。
- 索引版本是否需要和工具版本匹配。
- 资源大小对磁盘、内存和运行时间的影响。
- flow 是否会读取、创建或复用索引。

正常运行不应联网下载关键资源。确实需要在线资源时，应该作为独立准备步骤或独立 data app 设计，而不是隐藏在 flow 的主路径中。

## 7. 依赖声明

flow app 必须显式声明依赖的 taf-tool。不要依赖宿主机上的生信命令。

`taffish.toml` 中的键是未加引号的命令基础名，值写完整包装版本。下例中的三条调用只是版本探针：

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
taf-fastp = "1.4.0-r1"
```

`src/main.taf` 中通过 `[[taf: ...]]` 调用依赖：

```taf
[[taf: taf-fastqc-v0.12.1-r1 fastqc --version]] || exit 1
[[taf: taf-fastp-v1.4.0-r1 fastp --version]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc --version]]
```

`taf check` 核对调用和声明，不改写清单。确认主文件后保存原清单，用 `taf build` [同步依赖](flow-dependencies.cn.md#依赖同步)，复查差异，再运行 `taf check`。依赖一致时保留原文件，变化时可能移除过时条目及节内注释。多版本和含 `-v` 的示例见[依赖声明](flow-dependencies.cn.md#依赖声明)。开发时若[混用固定版本和默认命令](flow-dependencies.cn.md#mixed-calls)，发布前还要逐处固定调用版本。

更重要的是，`[[taf: ...]]` 应写在实际执行位置，而不是集中放在文件开头做“声明”。实现 flow 时可以先像写普通 shell 一样写出控制流：

```sh
samtools flagstat "$bam" > "$flagstat"
```

然后把核心生信命令替换为 taf 调用。这个独立片段还需 `taf-samtools = "1.23.1-r1"`；假定路径变量已经赋值：

```taf
export bam
[[taf: taf-samtools-v1.23.1-r1 samtools flagstat '"$bam"' ]] > "$flagstat"
```

上例的子启动器拼接 Shell 文本，`'"$bam"'` 让子脚本在执行时读取导出的路径。内联调用会自动补入 `--compile`，不加直接运行启动器时的 `--`。对照[终端、Flow 与 MCP](taf-script-tutorial.cn.md#wrapper-calls)核对引号和实参。

不要把所有 `[[taf: ...]]` 放入 `if false`、dummy block 或单独“依赖声明区”，再通过
`taffish_step_*`、`*_STEP`、`TAF_CMD` 或裸 `taf-xxx-v...` wrapper 间接执行。这样的源码
不利于审计，也容易让真实数据路径和依赖调用脱节。`commands.sh` 可以记录用户可读的命令文本，
但实际执行路径必须在 `src/main.taf` 的 call site 中看到 `[[taf: ...]]`。

flow 可以使用少量 shell 基础工具整理文件和表格，例如 `mkdir`、`cp`、`printf`、`awk`、`sed`、`sort`。但核心生信分析命令必须来自显式 taf 依赖。

更一般地说，任何需要普通用户在宿主机上额外安装的非 shell 原生命令，都不应该作为 flow 的隐藏依赖；应先封装为 tool app 或 data app，再由 flow 通过 `[[taf: ...]]` 调用。

## 8. 参数设计

推荐把参数分成三层。

必填参数：

- 输入文件或样本表。
- 参考文件、数据库或索引。
- 输出目录。

常用参数：

- `--threads`
- `--min-quality`
- `--keep-intermediate`
- `--force`
- `--resume`

高级参数：

- `@fastqc-step:`
- `@align-step:`
- `@count-step:`
- `--dry-run`

常用、稳定、会影响资源或结果解释的参数应该作为 flow 顶层领域参数暴露。底层工具的完整
原生参数面不建议全部提升成顶层 `--extra-*` 选项，而应按真实执行步骤组织成 step-scoped
`@:` 参数块。以下片段只说明参数位置，假定已验证的路径不含空格和 shell 特殊字符，输出目录专用于本次运行：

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

每个会影响分析结果、资源占用或主要报告内容的真实 `[[taf: ...]]` call site，推荐都有一个
唯一的 `(@:)<step-name>` 参数块，并在调用点使用 `::(@:)<step-name>::`。如果同一个 taf app
在同一 flow 中被多次调用，应按用途拆分，例如 `salmon-index-step`、
`salmon-quant-pe-step` 和 `salmon-quant-se-step`，不要用一个宽泛的 `salmon-step`
控制多种语义不同的调用。

`@:` 参数块是高级逃生口，不应成为普通运行路径的必需条件。`::(@:)<step-name>::`
默认展开必须为空；不要在源码、模板、shell 变量或 helper script 中给它预填默认参数。
flow 自己需要的默认底层工具参数应直接写在命令本体中，并作为正常行为文档化。用户显式
传入 `@step-name: ... @:` 时，才向该槽位追加本次运行的底层工具参数。

如果当前 flow 是高级 / umbrella flow，并且真实 call site 调用的是另一个 taf-subflow，
不要只在 subflow 外层追加一个 `::(@:)<subflow-step>::`。如果父 flow 已经把该 subflow
的稳定 CLI 参数都作为顶层参数暴露了，这个外层槽位通常不会带来新的控制能力。更有价值的
做法是桥接 subflow 内部已经公开的 tool step blocks：

```taf
ARGS
<!(--genome)genome>
<!(--annotation)annotation>
<!(--/-o)outdir>
<(@:)index-agat-convert-step>
<(@:)index-gffread-gtf-step>

RUN
<taffish>
[[taf: taf-rnaseq-index-flow-v0.2.0-r1 --genome ::genome:: --annotation ::annotation:: --outdir ::outdir:: @agat-convert-step: ::(@:)index-agat-convert-step:: @: @gffread-gtf-step: ::(@:)index-gffread-gtf-step:: @: ]]
```

实传参数块逐项编码，不要给整块再加引号。父子 Flow 都用参数块时，带空格的值和空串可以逐层传递；一旦后续步骤改用 `::*ARGV*::` 或命令模式拼接文本，就要重新核对最终工具收到的参数。

这里父级槽位 `index-agat-convert-step` 会被传给子流程的 `agat-convert-step`。父级命名
应带上父流程步骤或 subflow 前缀，避免不同 subflow 内部同名 tool step 混在一起。只有
确实需要把 subflow 自身的新模式、调试开关或未来扩展作为黑盒传入时，才额外保留
`@<subflow>-step:` 这种外层 passthrough；它不能替代内部 tool step 的桥接。

不使用任何 `@step:` 参数时，flow 也应该能完整跑通默认路径，产出标准结果、报告和
provenance。用户实际传入的 step 参数必须写入 `commands.sh` 和 `run.manifest.json`，
必要时也应进入 `methods.txt` 或 flow summary。文档应说明每个公开 `@step:` 对应哪个
底层 `[[taf: ...]]` 调用，以及哪些参数属于 flow-managed 契约、哪些属于高级用户自行承担
的底层工具参数。

只要 flow 暴露了公开 `@step:` 参数块，就必须让它们在用户文档中可发现：

- `docs/help.md` 中添加简短的纯文本 `Advanced step passthrough` 小节，说明语法、
  默认空和高级用途，并列出所有支持的 `@xxx-step:` 槽位。大量槽位可以按
  subflow/模块紧凑分组；终端 help 负责告诉用户有哪些逃生口，不展开成长表，
  也不替代上游工具完整手册。
- README 中添加 `Advanced Per-Step Passthrough` 或等价小节，说明槽位默认展开为空、
  普通运行不需要使用、只有显式传入时才影响对应 call site；同时给出完整槽位映射、
  一两个具体例子，并链接回本手册和 flow 精修 checklist。

源码或生成的 helper script 中新增、重命名或删除 `::(@:)<step-name>::` 时，必须同步更新
`docs/help.md`、README 和 `docs/interface.cwl`。

## 9. 数据如何流动

flow 文档应把每一步的数据流说清楚。推荐用以下格式描述：

```text
Step 1. 输入检查
输入：用户参数、样本表、参考文件
输出：00_inputs/input_files.tsv、01_logs/flow.log

Step 2. 原始 reads 质控
输入：FASTQ
工具：taf-fastqc
输出：03_results/fastqc/

Step 3. 报告汇总
输入：03_results/fastqc/
工具：taf-multiqc
输出：<report-dir>/multiqc_report.html
```

实现时也建议按 step 写日志：

```text
01_logs/steps/01_validate_inputs.log
01_logs/steps/02_fastqc.log
01_logs/steps/03_multiqc.log
```

这样用户看到失败时，可以直接定位到具体步骤。

## 10. Provenance 输出

每个正式 flow 都应该输出以下 provenance 文件。

`commands.sh` 记录实际执行过的关键命令：

```text
<report-dir>/commands.sh
```

要求：

- 命令顺序和 flow 步骤一致。
- 包含实际参数。
- 不写入 token、密码等敏感信息。
- 适合作为审计记录，不要求可以在任意环境完全原样复跑。

`<report-dir>/versions.tsv` 记录 Flow 本身和依赖的版本。三列之间用制表符分隔：

```text
tool	version	source
taf-ngs-qc-flow	0.1.0-r1	taffish flow
taf-fastqc	0.12.1-r1	taffish dependency
taf-multiqc	1.35-r2	taffish dependency
```

`run.manifest.json` 记录本次运行的结构化信息：

```json
{
  "flow": "ngs-qc-flow",
  "flow_version": "0.1.0-r1",
  "started_at": "2026-05-20T10:00:00+08:00",
  "outdir": "qc-out",
  "inputs": [],
  "parameters": {},
  "dependencies": [],
  "outputs": []
}
```

`<report-dir>/methods.txt` 给用户提供可复制到实验记录或方法部分的简短描述。它不是论文方法学的替代品，但应该讲清楚主要工具、版本、关键参数和结果目录。

`<report-dir>/flow_summary.tsv` 汇总最关键的样本级或项目级结果，方便快速检查。

## 11. 错误处理

flow 应该早失败、清楚失败。

推荐检查：

- 必填参数缺失时，显示简短 usage。
- 输入文件不存在时，指出具体路径。
- 输出目录已存在时，默认拒绝。
- 样本表格式错误时，指出行号和列名。
- 依赖命令失败时，指出步骤名和日志路径。
- 关键输出文件为空或不存在时，标记为失败。

要保留步骤退出码，在 `if` 的失败分支中先保存 `taf_status=$?`，再读日志。不要用 `tail` 或管道末端的成功状态代替步骤结果。核对产物确由本次运行生成。

不推荐：

- 忽略失败继续生成看似正常的报告。
- 自动覆盖已有结果。
- 在错误信息里只输出底层工具的一大段原始堆栈。
- 把临时文件留在当前目录。

## 12. 资源需求

README 和 help 中应给出资源建议。

建议写法：

```text
Resources:
  Small test: 2 CPU, 4 GB RAM, 2 GB disk
  Typical run: 4-8 CPU, 8-32 GB RAM
  Disk: at least 2-5x input FASTQ size, depending on intermediate retention
```

资源说明应该结合数据规模：

- FASTQ 流程按 reads 数量和压缩文件大小说明。
- 比对流程按基因组大小、索引大小和样本数说明。
- RNA-seq 流程按样本数、测序深度和参考索引说明。
- metagenomics 流程按数据库大小说明。
- assembly 流程按 reads 深度和基因组大小说明。

如果某一步可能成为瓶颈，要直接写出来。

## 13. Smoke 与测试数据

flow 的 smoke 不只是跑 `--help`。

至少应该检查：

- flow 命令可以启动。
- 依赖命令可以被调用并输出版本。
- 极小 fixture 可以跑通一条真实路径。
- 关键输出文件存在。
- `<report-dir>/commands.sh`、`<report-dir>/versions.tsv`、`<outdir>/run.manifest.json` 存在。
- 运行结束后没有在当前目录留下非预期文件。

fixture 应该尽量小，目标是验证封装、依赖、路径和最小功能，不替代科学正确性验证。

本地维护 flow app 时，推荐让 smoke 默认使用 Podman backend：

```sh
export TAFFISH_CONTAINER_BACKEND="${TAFFISH_CONTAINER_BACKEND:-podman}"
```

这是 smoke 脚本的默认值，不是 Core 的默认顺序。用户或 CI 已有设置时沿用原值。从 0.13.2 起，`taf run -b podman` 的显式请求优先于环境变量，会穿过无容器的父 Flow 传给每层自动内联调用。含 `container` 的标签服从该请求，具体标签如 `<docker:...>` 仍选 Docker。按[后端选择规则](container-apps.cn.md#backend-selection)逐步核对本地镜像。

官方 Hub 的 tool app 构建和生成测试可以继续使用 Docker；但 flow app 通常是在已有 taf-tool 和本地镜像基础上做组合验证，不应该在 smoke 中主动 `docker pull`、`podman pull` 或重新下载依赖镜像。依赖镜像缺失时，应清楚报错，提示用户先准备依赖 app 镜像或显式切换 backend，而不是静默下载。

## 14. 文档要求

每个 flow app 至少需要：

- README：面向网页和仓库浏览。
- `docs/help.md`：面向命令行终端。
- 输入示例：单样本或样本表。
- 输出目录说明：关键结果文件逐项解释。
- 报告说明：如果有 HTML 报告，说明它是否为 standalone，以及完整结果目录和单文件
  报告各自适合什么用途。
- 步骤说明：每一步输入、工具、输出。
- 资源需求：最小和推荐资源。
- 限制说明：哪些数据、物种、场景不适用。
- smoke 说明：测试数据覆盖了什么，不覆盖什么。

README 可以使用 Markdown；`docs/help.md` 必须保持纯文本手册风格。

### 从模板到本版参数描述

1. `taf new` 生成英文 CWL v1.2 的 `help-v1` 模板（UTF-8 JSON）。`taffish:status` 初始是 `template`，`taffish:entryCoverage` 为 `unknown`。先核对本版仓库、包名、命令、完整版本和入口，再填写父 Flow 的输入、至少一个基础用法及完整示例、结果与可能的写入。记录每一项的依据和缺口，不要只改状态。
2. 对编排入口设置 `taffish:form.entry.dispatch` 为 `flow`。固定调用没有用户可传的参数块时，省略 `slots`。公开步骤块则用 `taffish:form.slots` 记录 `key`、`marker`、适用用法 `uses`、说明 `doc` 和依据 `evidence`。已确认子入口时，用 `target` 指明仓库、包名、完整版本、命令和入口，用 `provided` 标出父流程已提供的子参数。子工具自己的选项和默认值仍归子工具描述。
3. 无法确定目标时，省略 `target` 和 `provided`，写清已知转交行为，降低受影响维度的覆盖等级，在 `taffish:coverage.gaps` 中为该槽单列 `impact=review` 的缺口，并在缺口的 `slots` 数组列出该槽的 `key`。参数能否如实转交也不确定时，另记绑定缺口。槽位描述不会生成参数；真正的传递由源码决定。
4. 完成核对后设为 `ready` 并运行 `taf check`。缺少描述或使用有效模板的项目仍可能通过本地检查。`ready` 允许明确的部分覆盖，不证明例子运行成功。[MCP 的步骤预览](flow-dependencies.cn.md#通过-mcp-查看步骤)也不能替代真实启动器的默认路径和参数转交测试。

## 15. 版本与发布

使用 TAFFISH 0.13.0 及以上版本发布 Flow 时，待发布提交须包含有效、状态为 `ready` 的 `docs/interface.cwl`，对应 Flow 自身的对外命令和完整包装版本。描述用户交给 Flow 的输入以及 Flow 产生的结果。[App 发布指南](app-developer-guide.cn.md#发布)

发布前先核对 [Flow Checklist](taf-flow-curation-checklist.cn.md) 和 Git 根。若项目放在其他 Git 仓库内，必须先让含 `taffish.toml` 的目录成为独立 Git 工作树根。检查 `git ls-files -- target/` 和 `git status --short --untracked-files=all`；发布的提交步骤会执行 `git add -A`，忽略规则不能移除已跟踪产物。

`taf publish` 默认预览。预览和只发布标签也要求本版 `ready` 描述进入所选提交；只有工作区文件或被忽略的文件不够。使用 `--release` 时另备有效 `release.md`。预览成功只说明计划通过，不代表已发布或已收录。

通常需要推进 release 的情况：

- 依赖工具版本变化。
- 默认参数变化。
- 输出目录结构变化。
- 新增或移除主要步骤。
- 修改输入样本表格式。
- 修复会影响结果的 bug。

已经发布的 Git tag、GitHub Release、image tag 和 Hub index record 都应视为不可变。修复应推进新 release，不覆盖历史。

## 16. 推荐优先开发的 flow 类型

在基础 taf-tool 足够扎实后，可以优先考虑以下 flow。

`taf-ngs-qc-flow`：

- 处理组学：通用 NGS / WGS / WES / RNA-seq 前置 QC。
- 输入：FASTQ 或样本表。
- 输出：FastQC 结果、可选 trimming 结果、MultiQC 报告、样本级摘要。
- 价值：最通用，教学和生产前检查都常用。

`taf-bam-qc-flow`：

- 处理组学：比对后的 DNA/RNA 数据。
- 输入：BAM/CRAM、参考基因组、可选 BED。
- 输出：flagstat、idxstats、coverage、duplication、MultiQC 报告。
- 价值：连接上游比对和下游变异/表达分析。

`taf-rnaseq-expression-flow`：

- 处理组学：RNA-seq 表达定量。
- 输入：FASTQ 样本表、参考索引、GTF。
- 输出：QC、比对或伪比对结果、gene/transcript count matrix、MultiQC 报告。
- 价值：用户需求高，但要清楚说明它是 lite/reference flow，不替代复杂差异分析项目。

`taf-assembly-qc-flow`：

- 处理组学：基因组或宏基因组组装结果 QC。
- 输入：assembly FASTA、可选 reads、可选 lineage/database。
- 输出：contig 统计、N50、BUSCO/QUAST 类报告、summary。
- 价值：组装后检查常见，但数据库和资源需求要写清楚。

## 17. 常见反模式

避免以下做法：

- flow 运行后在当前目录生成一堆 `tmp/`、`logs/`、`multiqc_data/`。
- 用宿主机上的 `samtools` 或 `fastqc`，但文档里说依赖已封装。
- 默认联网下载参考库。
- 把一个 50 GB 数据库打进镜像。
- smoke 只检查 `--help`。
- 输出报告很多，但没有一个清楚的 `flow_summary.tsv`。
- 文档只列命令，不解释每一步输出有什么用。
- 默认参数过于激进，却没有说明适用范围。

好的 flow 不一定复杂。它应该是透明、可审计、能跑通、能解释、能被用户放心迁移的。
