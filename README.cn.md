# TAFFISH 文档

[English](README.md) · [中文](README.cn.md) · [浏览 Hub](https://taffish.github.io/zh/) · [核心仓库](https://github.com/taffish/taffish)

TAFFISH 让你在现有脚本里直接调用带版本的生信工具和轻量流程。第一次使用，推荐[个人安装并试跑 FastQC](zh/quick-start.cn.md#install)，无需管理员权限。已经装好了？可以直接[按用途找工具](zh/quick-start.cn.md#find)或[核对脚本里的版本](zh/quick-start.cn.md#pin)。

**系统级安装**　要让整台设备上的用户都能使用 TAFFISH，请管理员查看[主仓库的全局安装步骤](https://github.com/taffish/taffish/blob/main/README-CN.md#标准安装)或[系统管理员指南](zh/system-administration.cn.md#系统级安装-taffish)。全局安装后，`taf` 仍默认管理个人 App。管理共享 App 时请显式加上 `--system`。

本指南适用于 **TAFFISH 0.13.2**。用 `taf --version` 检查本机版本。[升级与回退](zh/quick-start.cn.md#migration) · [Core 发布记录](https://github.com/taffish/taffish/releases) · 旧版文档 [0.13.1](https://github.com/taffish/taffish-docs/tree/v0.13.1) / [0.13.0](https://github.com/taffish/taffish-docs/tree/v0.13.0) / [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0) / [0.11.0](https://github.com/taffish/taffish-docs/tree/v0.11.0)

<a id="目录"></a>

## 推荐阅读路径

| 你现在想做什么？ | 从这里开始 | 如何确认结果 |
| --- | --- | --- |
| 第一次运行 | [快速开始](zh/quick-start.cn.md) | [核对 FastQC 输出](zh/quick-start.cn.md#first-run) · [只有索引刷新失败](zh/troubleshooting.cn.md#post-install) |
| 查找、安装和复用 App | [按用途搜索](zh/taffish-hub.cn.md#local-search) · [选定发行版](zh/index-json-spec.cn.md#select-release) | [查对应版本的参数资料](zh/app-interfaces.cn.md) · [记录准确版本](zh/index-json-spec.cn.md#compact-query) |
| 编写分析脚本或封装工具 | [写第一个 TAF 脚本](zh/taf-script-tutorial.cn.md) · [创建 App](zh/app-developer-guide.cn.md) | [修正一次编译错误](zh/taf-script-tutorial.cn.md#diagnose) · [检查参数传递](zh/taf-script-tutorial.cn.md#wrapper-calls) · [核对 Flow 依赖](zh/flow-dependencies.cn.md) |
| 让 AI 帮忙复核 | [使用随包 Skill](zh/agent-skill.cn.md) · [连接本机 MCP](zh/mcp-clients.cn.md) | [检查草稿](zh/agent-skill.cn.md#check-draft) · [复核完整命令预览](zh/taffish-mcp.cn.md#shell-pages) |
| 部署和维护 | [共享服务器与 HPC](zh/system-administration.cn.md) · [安全模型](zh/security-model.cn.md) | [检查安装收据](zh/troubleshooting.cn.md#receipt) · [按症状排查](zh/troubleshooting.cn.md) |

## Flow 门户与完整案例

想看一个工具怎样接入整份分析脚本，可以从 [Flow 门户](https://taffish.github.io/zh/flows/)进入 [RNA-seq 系列](https://taffish.github.io/rnaseq-flows/)，从准备参考基因组一直看到生成报告。对照[酵母示例报告](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/rnaseq_report.html)和[解读手册](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/report_interpretation.html)，看看交给同事时需要一起保留哪些输入、参数和结果。

<a id="文档之间的重复关系"></a>

## 文档分工

<a id="核心概念"></a>
<a id="用户指南"></a>

- **理解运行过程**　[什么是 TAFFISH](zh/taffish.cn.md)介绍脚本、命令和容器。[Hub 指南](zh/taffish-hub.cn.md)解释从发布到收录的过程。需要复核本机状态时，查[参数资料](zh/app-interfaces.cn.md)和 [MCP 使用指南](zh/taffish-mcp.cn.md)。

<a id="开发指南"></a>

- **交付工具或流程**　先看[容器化 App](zh/container-apps.cn.md)和 [App 精修手册](zh/taf-app-curation-guide.cn.md)。组合命令时，按 [Flow 开发指南](zh/taf-flow-developer-guide.cn.md)设计输入、输出和报告，再用[发布清单](zh/taf-flow-curation-checklist.cn.md)检查交付物。

<a id="规范文档"></a>

- **查字段**　[`taffish.toml` 规范](zh/taffish-toml-spec.cn.md)说明作者填写什么，[Index JSON 规范](zh/index-json-spec.cn.md)说明索引怎样记录版本、来源和测试结果。

<a id="安全模型"></a>

- **判断可信范围**　[安全模型](zh/security-model.cn.md)区分安装验证、容器权限、MCP 连接和用户批准。

## 源码开发

使用官方平台包无需另装 Lisp。要修改 `taf`、`taffish` 或 `taffish-mcp`，从[源码构建](https://github.com/taffish/taffish/blob/main/docs/dev/zh-CN/build-from-source.md)和[主线开发文档](https://github.com/taffish/taffish/tree/main/docs/dev/zh-CN)开始。[贡献指南](https://github.com/taffish/taffish/blob/main/CONTRIBUTING.md) · [私下报告安全问题](https://github.com/taffish/taffish/blob/main/SECURITY.md)

<a id="当前状态"></a>

## 在线 Hub

[网页](https://taffish.github.io/zh/)展示官方索引，`taf update` 刷新本地副本。公开自己的仓库后，仍须经组织审核才能进入官方 Hub。欢迎在 [Discussions](https://github.com/taffish/taffish/discussions) 提问或分享使用经验。

<a id="仓库结构"></a>

## 文档维护说明

在每页顶部切换 `en/` 和 `zh/` 两版。使用 Python 3.11 或更新版本，在仓库根运行 `python3 -B tests/check_docs.py` [离线核对](tests/check_docs.py)链接和示例语法。追加 `--bin-dir /path/to/bin`，用同批 0.13.2 三个程序验证本地检索、编译、临时安装与只读 MCP 示例。

## 许可证

本文档采用 [CC BY 4.0](LICENSE) 许可。
