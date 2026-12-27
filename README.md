# TAFFISH Documentation

[English](README.md) · [中文](README.cn.md) · [Browse the Hub](https://taffish.github.io/en/) · [Core repository](https://github.com/taffish/taffish)

Use versioned bioinformatics tools and lightweight workflows in your existing scripts. New to TAFFISH? We recommend [installing it for your account and trying FastQC](en/quick-start.en.md#install). A personal install requires no administrator privileges. Already set up? [Find a tool by task](en/quick-start.en.md#find) or [pin a release in your script](en/quick-start.en.md#pin).

For a **system-wide install**, an administrator can follow the [Core installation instructions](https://github.com/taffish/taffish/blob/main/README.md#standard-install) or the [system administrator guide](en/system-administration.en.md#install-taffish-system-wide). The core is available to everyone on the machine, but `taf` still manages your personal Apps by default. Specify `--system` to manage shared Apps.

These guides cover **TAFFISH 0.13.2**. Check your installation with `taf --version`. [Upgrade or roll back](en/quick-start.en.md#migration) · [Core releases](https://github.com/taffish/taffish/releases) · Previous guides [0.13.1](https://github.com/taffish/taffish-docs/tree/v0.13.1) / [0.13.0](https://github.com/taffish/taffish-docs/tree/v0.13.0) / [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0) / [0.11.0](https://github.com/taffish/taffish-docs/tree/v0.11.0)

<a id="table-of-contents"></a>

## Recommended Reading Paths

| What would you like to do? | Start here | Check your result |
| --- | --- | --- |
| Run your first tool | [Quick Start](en/quick-start.en.md) | [Expected FastQC output](en/quick-start.en.md#first-run) · [Recover from an Index warning](en/troubleshooting.en.md#post-install) |
| Find, install and reuse an App | [Search by task](en/taffish-hub.en.md#local-search) · [Choose a release](en/index-json-spec.en.md#select-release) | [Look up parameters for that release](en/app-interfaces.en.md) · [Record the exact version](en/index-json-spec.en.md#compact-query) |
| Write a script or package a tool | [Write your first TAF script](en/taf-script-tutorial.en.md) · [Create an App](en/app-developer-guide.en.md) | [Fix a compiler error](en/taf-script-tutorial.en.md#diagnose) · [Check wrapper arguments](en/taf-script-tutorial.en.md#wrapper-calls) · [Review Flow dependencies](en/flow-dependencies.en.md) |
| Review an analysis with AI | [Use the bundled Skill](en/agent-skill.en.md) · [Connect a local MCP server](en/mcp-clients.en.md) | [Check a draft](en/agent-skill.en.md#check-draft) · [Verify a complete command preview](en/taffish-mcp.en.md#shell-pages) |
| Deploy and maintain | [Shared servers and HPC](en/system-administration.en.md) · [Security model](en/security-model.en.md) | [Inspect installation receipts](en/troubleshooting.en.md#receipt) · [Troubleshoot by symptom](en/troubleshooting.en.md) |

## Flow Portal and Complete Example

To see how individual commands fit together, open the [Flow Portal](https://taffish.github.io/en/flows/) and follow the [RNA-seq Flow Family](https://taffish.github.io/rnaseq-flows/) from reference preparation to reporting. Compare the [yeast report](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/rnaseq_report.html) with its [interpretation guide](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/report_interpretation.html) to identify the inputs, settings and results to share with a colleague.

<a id="how-the-documents-overlap"></a>

## Document Roles

<a id="core-concepts"></a>
<a id="user-guides"></a>

- **Understand a command.** [What Is TAFFISH?](en/taffish.en.md) covers scripts, commands and containers. The [Hub guide](en/taffish-hub.en.md) follows an App from release to indexing. For local checks, see [App interfaces](en/app-interfaces.en.md) and the [MCP guide](en/taffish-mcp.en.md).

<a id="developer-guides"></a>

- **Prepare a tool or Flow.** See [containerized Apps](en/container-apps.en.md) and the [App curation guide](en/taf-app-curation-guide.en.md). Use the [Flow developer guide](en/taf-flow-developer-guide.en.md) to design inputs, outputs and reports, then go through the [release checklist](en/taf-flow-curation-checklist.en.md).

<a id="specifications"></a>

- **Look up a field.** The [`taffish.toml` specification](en/taffish-toml-spec.en.md) describes what authors supply. The [Index JSON specification](en/index-json-spec.en.md) covers recorded versions, sources and test results.

<a id="security-model"></a>

- **Check what to trust.** The [security model](en/security-model.en.md) covers installer checks, container access, MCP connections and user approval.

## Source Development

The official packages include the Lisp runtime. To work on `taf`, `taffish` or `taffish-mcp`, see [Build From Source](https://github.com/taffish/taffish/blob/main/docs/dev/en/build-from-source.md) and the [developer docs on main](https://github.com/taffish/taffish/tree/main/docs/dev/en). [Contributing](https://github.com/taffish/taffish/blob/main/CONTRIBUTING.md) · [Report a security issue privately](https://github.com/taffish/taffish/blob/main/SECURITY.md)

<a id="status"></a>

## Online Hub

The [website](https://taffish.github.io/en/) displays the official Index. Run `taf update` to refresh your local copy. After publishing your repository, submit the App for review before it can appear on the official Hub. Ask questions or share workflows in [Discussions](https://github.com/taffish/taffish/discussions).

<a id="repository-layout"></a>

## Documentation Policy

Switch between `en/` and `zh/` at the top of any page. With Python 3.11 or later, run `python3 -B tests/check_docs.py` from this repository’s root to [check links and example syntax offline](tests/check_docs.py). Add `--bin-dir /path/to/bin` to test local searches, compilation, a temporary installation and read-only MCP examples with all three programs from the same 0.13.2 build.

## License

The documentation is licensed under [CC BY 4.0](LICENSE).
