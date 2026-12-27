# 什么是 TAFFISH Hub

[English](../en/taffish-hub.en.md) | [中文](taffish-hub.cn.md)

[TAFFISH Hub](https://taffish.github.io/zh/) 让你在安装前回答三个问题：哪个工具或流程能做这件事？该装哪一版？运行前还缺什么？可以先在网页上查用法、试填参数，再把命令草稿带回自己的终端。**网页不读取本地数据文件，也不安装或运行 App。**

## 目录

- [搜索并选定版本](#choose) · [查用法、参数和原版帮助](#guide) · [试填和复制命令](#draft)
- [保存复现记录](#record) · [Flow 门户与示例报告](#flow-门户) · [按用途搜索](#local-search) · [查找并安装 App](#查找并安装-app)
- [给 AI 的公开入口](#ai) · [从发布到收录](#publication) · [镜像与内部来源](#镜像与内部来源支持)

<a id="为什么需要-hub"></a>
<a id="发现元数据"></a>
<a id="choose"></a>

## 搜索并选定版本

知道名字时，在首页输入 `scanpy` 或 `taf-scanpy`。只知道目标时，可以[按任务浏览](https://taffish.github.io/zh/tasks/)，也可以搜索命令入口或选项。先看命中的是具体用法，还是简介或标签。比如命中了文件格式，还要查它是输入还是输出。

打开 [Scanpy 1.13.1-r1](https://taffish.github.io/zh/apps/scanpy/1.13.1-r1/)，点「查看应用详情」。分享时保留这个带版本的链接。切换版本后，重新核对以下信息：

- **完整包装版本**：`1.13.1` 是软件版本，`-r1` 是包装修订号。同一软件版本可以有不同的启动器和参数说明。复跑时按原记录选，不要用列表第一项替代。
- **默认版本**：没有指定版本时，`taf install scanpy` 采用本地索引的推荐值 `latest`。它可能为空，也不一定是最近收录、版本号最高或本机别名指向的版本。没有推荐时，显式选择已收录的完整版本。
- **来源和环境**：在「应用概览」核对封装仓库、固定提交、上游软件、许可、平台要求和依赖。需要引用原工具时，沿上游链接核对论文和版本；封装许可不能替代上游许可。

<a id="上游来源信息"></a>
<a id="平台约束"></a>
<a id="smoke-与-trust-元数据"></a>

「本版测试」区分声明的测试命令与实际检查记录。展开后查看后端、必需或建议策略、实测平台和时间。镜像列出某架构，不表示在该架构上跑过测试；一项基础检查通过也不能证明整条分析或科学结论成立。

<a id="guide"></a>

## 查用法、参数和原版帮助

从问题出发，打开「用法指南」，按任务查示例、前提、可能的结果和写入风险。已经知道命令时，打开「命令与参数」，在对应入口核对选项的拼写、取值、默认行为和组合条件。

例如在 Scanpy 中，查看当前数据目录用 `taf-scanpy scanpy settings`，无需分析文件；运行自己的 Python 脚本则用 `taf-scanpy python`。后者如何读写数据取决于脚本，不能从前者的说明推断。

结构化指南来自这一版核实过的 `help-v1` 参数描述，可能随 App 发布，也可能来自参数库。**没有指南仍可查原版帮助。** 例如，[FastQC 0.12.1-r1](https://taffish.github.io/zh/apps/fastqc/0.12.1-r1/) 在[这份索引](https://github.com/taffish/taffish-index/blob/c64f2014d256c5b85c9ad464350657b462a2d65d/index/packages/fastqc.json)中没有参数描述。点「原版帮助」即可查看[该包装提交的英文说明](https://github.com/taffish/fastqc/blob/b2d0f73557f33386000c2d80428a20054192102e/docs/help.md)，仍可安装该版。其他版本的指南只适用于相应版本。页面加载失败不等于缺件，资料也可能在软件版本不变时补齐。

<a id="draft"></a>

## 试填和复制命令

1. 在 Scanpy 的「用法指南」找到运行脚本的用法，点「生成命令」。在「命令生成器」中，可从示例开始，也可以自行填写。灰色占位文字不算已填。
2. 试填脚本 `analysis.py`，再把 `input.h5ad`、`normalized.h5ad` 依次填为两个脚本参数。它们只是示例名称。运行前检查脚本是否可信、参数顺序是否吻合、容器能否看到路径、输出是否可能覆盖原件。
3. **标准模式**只列当前用法的参数。**专家模式**允许添加同一命令入口的其他参数。若调用超出已核实范围，按「自定义草稿」或「适用性待核实」处理，不再沿用原用法的结果预测。已有硬性检查仍生效。切回标准模式前，确认是否移除额外参数及其引用设置。
4. 核对「终端命令」里的版本化启动器、每个参数和引号。若「复制命令」不可用，先看缺失值、路径重合、标准输入或参数绑定等提示。复制的是可编辑的 POSIX shell 草稿；需要的管道、重定向和输出捕获还要单独检查。

**引号在哪一层生效？** 「原样」可能让带空格的值被拆开。「外单」「外双」用于本机 shell，外层引号通常会被去掉；若包装器还要交给下一层 shell 解析，可按本版帮助选择「内单」「内双」保留引号。在相应层，单引号保留字面值，双引号仍允许变量展开。Hub 不展开变量，也不能确认最终传参。

**从草稿到预览。** 先用 `taf which` 确认本机启动器，再按[同一调用的不同写法](taf-script-tutorial.cn.md#wrapper-calls)核对 `--compile` 输出。不要把终端命令整行粘到 MCP 的 `args`，也不要把表单里的引号当作数据传入[结构化输入](taffish-mcp.cn.md#app-values)。

**能复制不代表能运行。** 例如，包装器把参数拼成 Shell 文本时，标题 `A (B)` 只加外层引号就可能在下一层报语法错误。改用内层单引号，确认生成的命令仍保留 `'A (B)'`。若首个选项是给上游程序的 `--version`，直接运行时用 `启动器 -- --version`，预览时用 `启动器 --compile --version`。

直接改写终端命令会产生未经校验的手工草稿。此时下方检查只针对表单，继续填表不会改写手工稿。要重新跟随表单，先保存所需修改，再点「恢复表单生成」。

<a id="record"></a>

## 保存复现记录

在「应用概览 → 复现与资料」下载本版空白 JSON 模板。保留 `build` 和 `reference` 中的公开来源，在项目内的副本填写 `local_only`，不要上传私有路径、数据或日志。

- 运行前：写明要比较什么、比较单位、规则与容差，记录输入和参考数据的版本与摘要。
- 运行后：补记实际使用的软件、镜像摘要、平台、后端、参数及默认值、随机种子、线程、运行日志、输出摘要和观察到的差异。

即使没有结构化指南也能有模板。`state: blank` 表示空白表，不是安装凭据或执行日志。有关比较方法，见[如何核对结果](https://taffish.github.io/zh/knowledge/)。

<a id="依赖信息"></a>

## Flow 门户

从 [Flow 门户](https://taffish.github.io/zh/flows/) 按研究方向找路线，比较代表性输入和产物，再到具体 Flow 版本查看直接依赖和安装顺序。同一依赖列出多个版本时，可能都需要安装，并非任选其一。若依赖版本未完全确定，先核对再安装。

[RNA-seq Flow Family](https://taffish.github.io/rnaseq-flows/) 解释多个命令如何衔接，门户本身不是可安装的 Flow。可对照[酵母有参示例报告](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/rnaseq_report.html)和[解读手册](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/report_interpretation.html)了解输出。同一份报告可能同时链接到产出结果的流程和汇编报告的流程，不代表两次独立验证，也不代替自己的运行结果。

<a id="用户如何被服务"></a>

## 查找并安装 App

先按[快速开始](quick-start.cn.md)安装 TAFFISH，用 `taf --version` 核对本机版本。以下命令以 0.13.2 的个人范围为例。刷新索引和从公开仓库安装都需要联网，安装还需要 Git。运行 FastQC 才需要容器后端。

<a id="local-search"></a>

### 只知道要做什么时

例如，要做质量控制，但还不知道用哪个工具，可以按用途查本地索引。

```sh
taf update --user
taf search "quality control" --limit 3 --compact --json
```

`taf update` 刷新索引并尝试核验参数库清单，保留已装 App。已有缓存时可离线运行第二行。搜索词都要命中，可以分散在不同字段里。查看 `summary` 和 `matched_fields`，区分工具适用的数据和用途。结果随索引变化，列表第一项未必适合你的数据。

从 0.13.1 起，`taf search` 也检索包的推荐版本中的摘要、关键词和分类。核对特定版本支持的参数时，请打开[该版指南](#guide)或[本机参数资料](app-interfaces.cn.md)。使用 [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/zh/taffish-hub.cn.md) 时可先在网页按用途搜索，再用包名或命令名查本地索引。

### 知道工具和版本时

以下以 FastQC 为例。若还没有本地缓存，先运行 `taf update --user`。若已在个人范围安装 `0.12.1-r1`，请跳过两段示例中的 `taf install` 行，直接核对已安装的版本。

```sh
taf search --user fastqc
taf info --user fastqc 0.12.1-r1
taf install --user --dry-run fastqc 0.12.1-r1
```

用 `taf list --online --json` 可以离线查看缓存中各包的版本列表 `versions` 和默认推荐 `latest_version_id`。在脚本中可用 [`taf info --compact --json`](index-json-spec.cn.md#compact-query) 区分推荐版本、实际选中版本和再次选择所需的参数。

`taf info` 查看索引中的发行记录。查询和普通索引安装时，只写 `0.12.1` 会选择这个软件版本在索引中的最高包装修订。要固定 `-r1`，预演和安装都写全。确认安装计划后，可以安装该版、检查本机启动器，再查询上游软件版本。

若使用系统级 Core 和 Apptainer，首次运行前先用个人账号执行 `taf doctor --init --user`，补建个人缓存目录。

```sh
taf install --user fastqc 0.12.1-r1
taf which --user fastqc 0.12.1-r1
command -v taf-fastqc-v0.12.1-r1
taf-fastqc-v0.12.1-r1 -- --version
```

安装器按该版本的记录处理依赖、取得源码并构建版本化启动器。未带版本号的 `taf-fastqc` 会指向同一安装范围和命令目录内该命令已装的最高版本，可能与刚装的版本不同。先对照 `taf which` 给出的安装路径和 `command -v` 找到的启动器。路径不符时，先检查 `PATH` 和安装范围。

最后一行才启动 FastQC，首次可能下载镜像。分隔符 `--` 把 `--version` 交给 FastQC，预期显示 `FastQC v0.12.1`。省去分隔符则查询 TAFFISH 包版本。

- 网页与本地不一致时，用 `taf doctor index` 检查索引、`taf doctor hub` 检查安装。查询系统级 App 时加 `--system`。共享索引和 App 由管理员维护，个人缓存仍用 `--user` 初始化。
- 只想更新已安装版本的参数说明，见 [App Interface 指南](app-interfaces.cn.md)。更新资料、升级软件和修复启动器是不同操作。
- `taf list` 查看已安装版本，`taf outdated` 查更新。`taf upgrade` 和 `taf prune` 默认预览；后者只考虑能确认更旧的同源版本，并要求推荐版本已安装且验证通过。私有项目可用 `taf install --from .` 从项目目录安装，不查公开索引，依赖自行准备。

<a id="ai"></a>

## 给 AI 的公开入口

从 [llms.txt](https://taffish.github.io/llms.txt) 查任务、选项或入口。已知名称可直接读 [Scanpy 版本目录](https://taffish.github.io/ai/scanpy/index.json)这样的公开 JSON。按完整版本选行，核对[站点构建收据](https://taffish.github.io/build-receipt.json)、来源提交和描述摘要，按声明链接的文件解析相对地址。`guide` 提供无脚本阅读版，`lookup` 可查入口和参数，`worksheet` 指向空白模板。只有该行明确为 `status=missing` 才能确认本次构建缺描述。

公开检索只用公开词。回到本机后，用 CLI 或 MCP 重新核对安装范围、版本、启动器和实际参数资料。网页不能证明已安装，也不能授予执行权限。见 [AI 公开查询约定](https://github.com/taffish/taffish.github.io/blob/main/AI-CONTRACT.md)和[随包 Skill](agent-skill.cn.md)。

<a id="当前仓库布局"></a>
<a id="数据流"></a>
<a id="自动化"></a>
<a id="publication"></a>

## 从发布到收录

<a id="app-镜像构建"></a>
<a id="app-发现规则"></a>
<a id="taffish-index"></a>
<a id="taffishgithubio"></a>
<a id="github"></a>

1. **App 仓库**发布 `v<version>-r<release>` 标签，容器镜像由该仓库自己的工作流构建。发布成功并不等于已被收录。
2. **[TAFFISH Index](https://github.com/taffish/taffish-index)** 定期或按手动请求检查标签、`taffish.toml`、脚本、帮助与仓库身份。新容器版还需核对镜像摘要和平台，通过必需后端的 smoke 检查。建议性检查失败单列；符合条件的旧证据可复用。未收录时查[索引报告](https://github.com/taffish/taffish-index/blob/main/index/reports/latest.json)。
3. **[Hub 网页](https://github.com/taffish/taffish.github.io)** 定时检查更新，也能在 Index 发布新提交后接收刷新请求。网站固定索引提交和它指定的参数库快照，验证后生成静态页面与 AI 资料，再通过 GitHub Pages 部署。网页、公开索引和本机缓存可能处于不同时间点。`bindings_verified` 表示已声明的绑定通过核对，不代表每版都有说明。
4. **[GitHub 组织主页](https://github.com/taffish)** 提供项目入口；本机 `taf update` 读取索引，`taf install` 使用本地缓存，不解析网页。

<a id="index-数据模型"></a>
<a id="index-metadata-overrides"></a>

完整索引为 `index/index.json`，另有 `packages/` 和 `commands/` 分片。维护者可在索引侧补充发现信息和已有上游的归属、引用信息，不改发行标签、源码提交、镜像或测试结果。字段与参数描述选择规则见 [Index JSON 规范](index-json-spec.cn.md#interface-source)。

<a id="访问与发布权限"></a>

## 开发者如何发布 App

公开浏览无需发布权限。官方收录需维护者审核并确认仓库归属，只有获授权的组织成员才能发布官方 App。按 [App 开发者指南](app-developer-guide.cn.md#发布)检查、构建和测试，在发布前预览所选渠道及参数。从 0.13.0 起，`taf publish`（含 `--dry-run`）要求发行提交中的 `docs/interface.cwl` 是有效、标为 `ready` 且与完整包装版本相符的英文 `help-v1` 描述。需要 GitHub Release 时先准备 `release.md`。

<a id="当前边界"></a>

## 镜像与内部来源支持

`config.toml` 中的 `[index].url` 控制索引下载位置，`[[source.rewrite]]` 控制安装时的 Git 来源。镜像应保留仓库、标签和对应提交。请另查 GHCR 等容器仓库的可达性。

参数库的下载站点由实际选用的索引地址决定。官方 GitHub 和 Gitee 索引各从本站取件。自定义 HTTP(S) 地址只能提供索引。用本地文件或 `file://` 时，把相应的 `interface-catalog/<commit>/` 放在索引文件旁。详见[逐版参数资料](index-json-spec.cn.md#interface-source)和[系统管理员指南](system-administration.cn.md)。
