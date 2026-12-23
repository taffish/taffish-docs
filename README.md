# TAFFISH Documentation

[English](README.md) | [中文](README.cn.md)

TAFFISH packages bioinformatics tools and lightweight workflows as commands. Find a release on the Hub, install it with `taf`, then use its versioned command in a terminal or script.

**[Browse the Hub](https://taffish.github.io/en/)** · [Install and run an App](en/quick-start.en.md) · [Look up version-specific help](en/app-interfaces.en.md) · [Work with an AI assistant](en/agent-skill.en.md)

> **TAFFISH 0.13.0** · Check `taf --version` and download the [0.13.0 package for your platform](https://github.com/taffish/taffish/releases/tag/v0.13.0). For older installations, see the [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0) or [0.11.0](https://github.com/taffish/taffish-docs/tree/v0.11.0) docs.

<a id="table-of-contents"></a>

## Recommended Reading Paths

| I want to… | Start here | Next, if needed |
| --- | --- | --- |
| Use an existing app | [Quick Start](en/quick-start.en.md) | [Troubleshooting](en/troubleshooting.en.md) if a command fails |
| Upgrade or roll back | [Migration steps](en/quick-start.en.md#migration) | [Installer receipts and Skill problems](en/troubleshooting.en.md#receipt) |
| Pin a release in a script | [Choose a version and packaging revision](en/quick-start.en.md#install-an-app) | [How the Index resolves versions](en/index-json-spec.en.md) |
| Inspect or update parameter help | [App interfaces](en/app-interfaces.en.md) | [Index bindings](en/index-json-spec.en.md#interface-source) |
| Check an analysis with AI | [Bundled Skill](en/agent-skill.en.md) | [Local MCP](en/taffish-mcp.en.md) · [Client setup](en/mcp-clients.en.md) |
| Set up a shared server or HPC system | [System Administration](en/system-administration.en.md) | [Security Model](en/security-model.en.md) for trust decisions |
| Find a Flow for an analysis | [TAFFISH Flow Portal](https://taffish.github.io/en/flows/) | [RNA-seq example and reports](#flow-portal-and-complete-example) |
| Learn the `.taf` language | [TAF Script Tutorial](en/taf-script-tutorial.en.md) | [What Is TAFFISH?](en/taffish.en.md) for syntax and CLI details |
| Write a tool app | [App Developer Guide](en/app-developer-guide.en.md) | [`taffish.toml` Specification](en/taffish-toml-spec.en.md) for manifest fields |
| Package a tool that runs in a container | [App Developer Guide](en/app-developer-guide.en.md) | [Containerized App Best Practices](en/container-apps.en.md) for images, mounts, and smoke tests |
| Prepare an app for the official Hub | [Official taf-app Curation Guide](en/taf-app-curation-guide.en.md) | [Augustus](https://github.com/taffish/augustus) as a worked example |
| Combine tools into a Flow | [Flow and Dependencies](en/flow-dependencies.en.md) | [Flow Developer Guide](en/taf-flow-developer-guide.en.md), then the [pre-publication checklist](en/taf-flow-curation-checklist.en.md) |
| Understand how an app gets into the index | [What Is TAFFISH Hub?](en/taffish-hub.en.md) | [Index JSON Specification](en/index-json-spec.en.md) for version records and test results |
| Check what TAFFISH verifies | [Security Model](en/security-model.en.md) | [Index JSON Specification](en/index-json-spec.en.md) for recorded checks |
| Build or modify TAFFISH itself | [Build From Source](https://github.com/taffish/taffish/blob/main/docs/dev/en/build-from-source.md) | [Source development and contributing](#source-development) |

## Flow Portal and Complete Example

The [Flow Portal](https://taffish.github.io/en/flows/) lists official Flow families. For a worked example, follow the [RNA-seq Flow Family](https://taffish.github.io/rnaseq-flows/) from reference preparation to the final report. It shows how versioned shell commands fit together; you can also call those commands from an existing workflow engine. Open the [yeast report](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/rnaseq_report.html) alongside the [interpretation guide](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/report_interpretation.html) to read the results.

<a id="how-the-documents-overlap"></a>

## Document Roles

Use a tutorial to try an example, a guide to carry out a task, and a specification to look up an exact field.

### Core Concepts

- [What Is TAFFISH?](en/taffish.en.md) explains how a `.taf` script becomes a shell command, how it handles arguments and containers, and where [MCP fits](en/taffish.en.md#mcp--ai-integration).
- [What Is TAFFISH Hub?](en/taffish-hub.en.md) follows an app from its GitHub release through index checks to the version a user can install.

### User Guides

- [Quick Start](en/quick-start.en.md): install and run FastQC. Return here to install a private or local app with `taf install --from`, check for updates with `taf outdated`, or manage installed versions with `taf upgrade` and `taf prune`.
- [System Administration](en/system-administration.en.md): configure shared installs, permissions, shell completion, Vim files, and container policy.
- [App interfaces](en/app-interfaces.en.md): distinguish a Hub recommendation from the installed version and its active help.
- [AI assistance](en/agent-skill.en.md): move from public references to local checks. For registered servers, see [client setup](en/mcp-clients.en.md) and [MCP modes](en/taffish-mcp.en.md).
- [Troubleshooting](en/troubleshooting.en.md): diagnose failures in installation, mirror access, container startup, or the installed app command.

### Developer Guides

- [TAF Script Tutorial](en/taf-script-tutorial.en.md): write a `.taf` script and pass arguments to it. The [App Developer Guide](en/app-developer-guide.en.md) takes an app from `taf new` through testing, building, preparing `release.md`, and publishing.
- [Containerized App Best Practices](en/container-apps.en.md): build the image, declare smoke tests, and check behavior across Docker, Podman, and Apptainer. Use it to distinguish app requirements (`$@[target: args]`) from local backend settings (`TAFFISH_CONTAINER_BACKEND` and options such as `TAFFISH_PODMAN_RUN_ARGS`).
- [Official taf-app Curation Guide](en/taf-app-curation-guide.en.md): review a Hub app's help, version, smoke tests, and release before submitting it for inclusion.
- [Flow and Dependencies](en/flow-dependencies.en.md): declare exact dependency versions and call them with `[[taf: ...]]` and `@:` parameter blocks. Use the [Flow Developer Guide](en/taf-flow-developer-guide.en.md) to design inputs, outputs, and provenance; use the [Flow Curation Checklist](en/taf-flow-curation-checklist.en.md) before release.

### Specifications

- [`taffish.toml` Specification](en/taffish-toml-spec.en.md): look up fields an app author writes, including `[smoke]`, `[meta]`, and `[upstream]`.
- [Index JSON Specification](en/index-json-spec.en.md): look up what the Hub records for a version, including source identity, container digests, smoke results, and metadata overrides.

### Security Model

The [Security Model](en/security-model.en.md) explains what the installer verifies, how the Hub and `taf install` check releases and `source.commit`, and where trust in mirrors, containers, and MCP clients begins and ends.

## Source Development

The compiler, `taf`, and `taffish-mcp` live in [taffish/taffish](https://github.com/taffish/taffish). Using the official platform packages does not require installing Lisp. To build TAFFISH itself, use the [main-branch build guide](https://github.com/taffish/taffish/blob/main/docs/dev/en/build-from-source.md): it separates the official SBCL/macOS and LispWorks/Linux builds from CCL and ECL development builds and their requirements. The [source-tree developer docs](https://github.com/taffish/taffish/tree/main/docs/dev/en) cover architecture and release engineering; [Contributing](https://github.com/taffish/taffish/blob/main/CONTRIBUTING.md) covers tests and patches. To report a vulnerability privately, follow the [Security Policy](https://github.com/taffish/taffish/blob/main/SECURITY.md).

<a id="status"></a>

## Online Hub

Browse apps at [taffish.github.io](https://taffish.github.io/en/). The website reads the official index; `taf update` refreshes the local copy used by `taf`. The `taffish` GitHub organization reviews apps for inclusion. To propose an app or request organization membership, contact the maintainers; publishing your own repository does not automatically list it in the official Hub.

<a id="repository-layout"></a>

## Documentation Policy

English guides live in `en/` and Chinese guides in `zh/`. Switch languages at the top of each page. These guides cover TAFFISH 0.13.0 and call out differences in older releases. For other versions, check the corresponding release notes and source code.

To check documentation changes offline, run [the checks](tests/check_docs.py) with Python 3.11 or later. `python3 -B tests/check_docs.py` checks local links and example syntax. Add `--bin-dir /path/to/bin` to check compilation and read-only MCP examples with all three commands from the same 0.13.0 build.

## License

The documentation is licensed under [CC BY 4.0](LICENSE).
