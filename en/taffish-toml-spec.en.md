# `taffish.toml` Specification

[English](taffish-toml-spec.en.md) | [中文](../zh/taffish-toml-spec.cn.md)

`taffish.toml` is the core metadata file for a TAFFISH app. `taf check`, `taf build`, `taf publish`, `taffish-index`, and TAFFISH Hub all depend on it to understand an app.

This document targets TAFFISH 0.13.2. Start a tool with `taf new my-tool --tool` or a flow with `taf new my-flow --flow`. Project checks, publishing requirements and Hub recommendations differ. Unlisted fields may be ignored. Older specifications: [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/taffish-toml-spec.en.md) · [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/taffish-toml-spec.en.md)

This is the field-level source of truth. For the practical development workflow,
see the [TAFFISH App Developer Guide](app-developer-guide.en.md). For container
practice, see [Containerized App Best Practices](container-apps.en.md). For
official Hub curation, see the
[Official taf-app Curation Guide](taf-app-curation-guide.en.md).

## Table Of Contents

- [Basic Principles](#basic-principles)
- [`[package]`](#package)
- [`[repository]`](#repository)
- [`[command]`](#command)
- [`[runtime]`](#runtime)
- [`[container]`](#container)
- [`[smoke]`](#smoke)
- [`[dependencies]`](#dependencies)
- [`[platform]`](#platform)
- [`[meta]`](#meta)
- [`[upstream]`](#upstream)
- [Tool Example](#tool-example)
- [Flow Example](#flow-example)
- [Version And Tag Rules](#version-and-tag-rules)
- [Common Errors](#common-errors)

## Basic Principles

`taffish.toml` uses a small TOML subset:

- Sections use `[section]`.
- Strings use double quotes.
- Booleans use `true` / `false`.
- Integers are used for release, CPU, memory, and similar fields.
- String arrays are used for multi-version dependencies and similar fields.
- The current project parser expects arrays on one line, for example
  `test = ["tool --help"]`.
- Containerized apps should provide `[smoke]` checks that are cheap, deterministic, and safe to run in Hub automation.

Use bare keys and whole-line comments. Inline comments, arrays of tables, nested tables, floats and other full TOML features are unsupported. Treat snippets as alternatives; do not define a key twice.

Projects also need `docs/help.md`. Interface fields belong in `docs/interface.cwl`, not TOML. `taf check` validates an existing file offline. A legacy project without one or a valid template can pass. `taf publish` (including previews and tag-only publication) requires a valid English `help-v1` description with status `ready` in the selected content. Explicit `partial` coverage with documented gaps is allowed.

## `[package]`

Required.

```toml
[package]
name = "my-tool"
kind = "tool"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `name` | string | yes | Nonempty, ASCII letters, digits, `-` and `_` only. Must not start with `-`. |
| `kind` | string | yes | `tool` or `flow`. |
| `version` | string | yes | Upstream or flow version. Must not be empty and must not contain spaces or tabs. |
| `release` | integer | yes | TAFFISH packaging release. Must be a positive integer. |
| `license` | string | no | Nonempty wrapper license. `taf new` defaults to `Apache-2.0`. Publishing separately requires actual license text in the root `LICENSE`. |
| `main` | string | yes | Main `.taf` path. Must be a project-relative path. |

`name` is the package name. It does not have to equal the command name, which is
defined by `[command].name`.

`kind` rules:

```toml
kind = "tool"
```

```toml
kind = "flow"
```

Use `tool` when the app wraps one executable or upstream tool. Use `flow` when the app composes multiple taf apps.

## `[repository]`

Required.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `url` | string | yes | Git repository URL for the app. |

Example:

```toml
[repository]
url = "https://github.com/taffish/my-tool"
```

`taf new` and `taf check` validate the URL format locally and accept other hosts such as GitLab. `taf publish` currently accepts only GitHub:

- `https://github.com/<owner>/<repo>`
- `git@github.com:<owner>/<repo>`
- `ssh://git@github.com/<owner>/<repo>`

The official Hub checks the repository identity. Use the App's canonical GitHub URL, not the upstream URL. Configure installation mirrors locally via `[[source.rewrite]]` without changing the project's identity.

## `[command]`

Required.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `name` | string | yes | Base command name. Must start with `taf-`. |

Example:

```toml
[command]
name = "taf-my-tool"
```

Built commands use this format:

```text
<command.name>-v<version>-r<release>
```

For example:

```text
taf-my-tool-v0.1.0-r1
```

The index also maps the base command name to the package so that users can search and install by command.

## `[runtime]`

Required.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `pipe` | boolean | yes | Whether the command is intended to work in pipelines. |
| `command_mode` | boolean | yes | Author's declaration of command-mode support. |

Typical tool app:

```toml
[runtime]
pipe = true
command_mode = true
```

`taf new --tool` defaults both fields to `true`; flows default both to `false`. They do not control dispatch. For `<taf-app:...>`, after wrapper option parsing, if the first runtime argument is nonempty after trimming spaces and tabs and does not start with `-`, all arguments are joined with spaces as a command replacing the default body.

- `taf-my-tool helper-command --help`: run a helper in the same environment.
- `taf-my-tool -- --help`: keep the default body and forward the option.
- `taf-my-tool -- sample.fa`: `--` only ends wrapper option parsing; the command still attempts to run `sample.fa`. Use `taf-my-tool my-tool sample.fa` for positional input.

These examples run the launcher directly. Omit the launcher’s `--` in compile previews and inline Flow calls. See [wrapper calls](taf-script-tutorial.en.md#wrapper-calls).

## `[container]`

Optional. Mainly used by containerized tool apps.

```toml
[container]
image = "ghcr.io/taffish/my-tool:0.1.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `image` | string | no | Container image used by the app. |
| `dockerfile` | string | no | Dockerfile path. Must be project-relative. |
| `build_platforms` | string | no | Image build platform list, commonly `linux/amd64,linux/arm64`. |

Rules:

- If `dockerfile` is set, the file must exist.
- If `image` is set, its tag must equal `<version>-r<release>` and the main file must contain a matching static container tag.
- Legacy `platforms` aliases `build_platforms`. If both are present, they must agree. `taf check` checks syntax. The `taf new --docker` workflow supports only `linux/amd64` and `linux/arm64` and rejects empty, duplicate or unsupported platforms. The published manifest must cover all declared platforms.
- `taf build --image` is a single local build, not a release matrix driven by `build_platforms`.

`[container]` describes the image metadata. Put the matching runtime tag in the file named by `[package].main` (by default `src/main.taf`).

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

## `[smoke]`

Required for containerized apps that declare `[container].image` or
`[container].dockerfile`. Optional for non-container apps.

`taf new my-tool --tool --docker` creates a placeholder section:

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["TODO"]
test = ["TODO --help"]
```

Replace the placeholders before running `taf check` or publishing:

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

Nested shell quoting is allowed. The recommended style is to keep TOML's outer
string quotes as double quotes and use single quotes inside shell snippets:

```toml
test = ["python -c 'import vina, rdkit, meeko, gemmi, prody'"]
```

TOML basic string escapes such as `\"` are supported by the index parser, but
the single-quote style is usually easier to read and review.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `backend` | string | no | Preferred smoke backend: `docker`, `podman`, or `apptainer`. Default is `docker`. |
| `timeout` | integer | no | Per-command timeout in seconds. Default is `60`. Must be positive. |
| `exist` | string array | no | Executable names that should be discoverable in the container `PATH`. |
| `test` | string array | no | Shell commands that should exit with status `0`. |

Rules:

- Containerized projects must define `[smoke]`.
- `exist` and `test` cannot both be empty.
- `taf check` rejects an entire item equal to `TODO` or `TODO --help` after trimming and ignoring case. A real executable or command such as `autodock4 --help` is not a placeholder. This structural check does not run the command.
- The Hub Index records the results of actual smoke checks. Required failures block acceptance of a new version; advisory failures are reported separately.

## `[dependencies]`

Mainly for flows. Declare dependencies for static calls explicitly.

```toml
[dependencies]
taf-dep-tool = "0.1.0-r1"
taf-align = ["1.0.0-r1", "1.1.0-r1"]
```

Rules:

- Key must be a taf command and must start with `taf-`.
- Value may be a string or a string array.
- Strings must not be empty.
- Arrays must not be empty.
- An app must not depend on itself.

Semantics:

```toml
taf-align = ["1.0.0-r1", "1.1.0-r1"]
```

means this flow needs both versions of `taf-align` to be installable. It does
not mean one of them can be chosen as an alternative.

Use bare command keys such as `taf-align`, without quotes. Values are normally full version IDs or `latest`. For reproducible flows, use full IDs, not a Git tag prefix or the short upstream version accepted by some queries.

- `taf-demo-vv0.1.0-r1` maps to `taf-demo = "v0.1.0-r1"`. Keep the version's own `v`.
- For versions containing `-v`, declare `taf-demo = "1-v2-r1"` before building to disambiguate `taf-demo-v1-v2-r1`. Also declaring `taf-demo-v1 = "2-r1"` makes `taf check` and `taf build` fail with an ambiguity error and leave the manifest intact.

When building a Flow command, `taf build` synchronizes `[dependencies]` from `[[taf:...]]` calls in the main file before checking the cache. Since 0.13.2, it leaves `taffish.toml` untouched when the commands and their versions match. Otherwise it regenerates the section, which may remove obsolete entries and comments within it. It writes a UTF-8 file in the same directory, preserves the original permission bits and atomically replaces the original.

If a dependency is undeclared, review the call, build the command, inspect the diff and rerun `taf check`. Older Linux/LispWorks builds could truncate a manifest containing non-ASCII text. See [recovering a Flow manifest](troubleshooting.en.md#flow-manifest).

## `[platform]`

Optional. Describes platform constraints, mainly for Hub display and future
installation decisions.

Example:

```toml
[platform]
os = "linux,darwin"
arch = "amd64,arm64"
container = "required"
min_cpus = 2
min_memory_mb = 4096
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `os` | string | no | Comma-separated operating system list. |
| `arch` | string | no | Comma-separated architecture list. |
| `container` | string | no | `optional`, `required`, or `forbidden`. Default is `optional`. |
| `min_cpus` | integer | no | Suggested minimum CPU count; positive integer. |
| `min_memory_mb` | integer | no | Suggested minimum memory in MB; positive integer. |

Current `container` meanings:

- `optional`: can run in a container, but may also run locally.
- `required`: requires a container environment.
- `forbidden`: should not run inside a container.

## `[meta]`

Optional. Describe the task and common aliases so people can find the App without knowing its name. The Hub website uses these fields for search, filtering and details. Starting with 0.13.1, `taf search` also checks the [`meta` fields](index-json-spec.en.md#meta) of the recommended release in the local index. After you edit the TOML file, the new description becomes searchable this way once the release is indexed, recommended and available in your refreshed local index.

Recommended app-side form:

```toml
[meta]
domain = "bioinformatics"
category = "sequence-alignment"
summary = "BLAST+ wrapper for sequence similarity search."
keywords = ["blast", "alignment", "sequence-search"]
```

| Field | Type | Description |
| --- | --- | --- |
| `domain` | string | Broad domain, for example `bioinformatics`, `chemistry`, `machine-learning`, or `general`. |
| `category` | string | More specific category token, for example `sequence-alignment`. |
| `summary` | string | One-sentence human-facing description. |
| `keywords` | string array | Search keywords and aliases. |

The default `taf new` skeleton intentionally does not create `[meta]`.
Maintainers can add it when preparing an app for public Hub/index discovery.

For new public releases, app maintainers should keep discovery metadata in
`taffish.toml`. The official index may use `metadata-overrides.toml` only to
supplement already published immutable records with index-side display metadata.

`taffish-index` also accepts `categories` and `description`. It maps `category`
to `categories` and uses `summary` if `description` is missing or blank, keeping both forms for compatibility.
Use [`taf search sequence-search --compact --json`](index-json-spec.en.md#compact-query) to see
which metadata fields matched. To check the exact indexed keywords for one release,
inspect `meta.keywords` in `taf info APP SELECTOR --json`.

## `[upstream]`

Optional. Describes upstream provenance. Its `license` is independent of the wrapper license. If both `repository` and the legacy alias `repo` are present, they must agree. This example illustrates fields, not image availability. Verify sources, licensing and citations for the actual version; do not guess.

```toml
[upstream]
name = "CD-HIT"
type = "github"
url = "https://github.com/weizhongli/cdhit"
homepage = "https://github.com/weizhongli/cdhit"
repository = "weizhongli/cdhit"
release_url = "https://github.com/weizhongli/cdhit/releases"
docker_image = "quay.io/biocontainers/cd-hit:4.8.1"
version = "4.8.1"
license = "GPL-2.0"
citation = "Fu et al. 2012"
doi = "10.1093/bioinformatics/bts565"
pmid = "23060610"
```

Supported fields:

| Field | Type | Description |
| --- | --- | --- |
| `name` | string | Upstream project name. |
| `type` | string | Source type. Recommended values: `official`, `github`, `gitlab`, `archive`, `docker`, `apt`, `conda`, `other`. |
| `url` | string | General upstream homepage, repository, or documentation URL. |
| `homepage` | string | Upstream homepage. |
| `repository` | string | Upstream repository, for example `weizhongli/cdhit`. |
| `repo` | string | Compatibility alias for `repository`; index output normalizes it to `repository`. |
| `release_url` | string | Upstream release page. |
| `docker_image` | string | Existing upstream Docker image. |
| `version` | string | Upstream version. |
| `license` | string | Upstream license. |
| `citation` | string | Citation text. |
| `doi` | string | DOI. |
| `pmid` | string | PubMed ID. |

If `[upstream]` is absent, or no valid fields exist, the index omits the
`upstream` field.

For new releases, prefer storing upstream metadata here. Index-side
`metadata-overrides.toml` can supplement upstream attribution fields such as
`license`, `citation`, `doi`, and `pmid` on historical immutable records that
already have upstream data, but it does not replace the app-side source of truth
for new packages.

## Tool Example

These examples illustrate field combinations, not current version or image availability in the index.

```toml
[package]
name = "blast"
kind = "tool"
version = "2.16.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/blast"

[command]
name = "taf-blast"

[runtime]
pipe = true
command_mode = true

[container]
image = "ghcr.io/taffish/blast:2.16.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"

[smoke]
backend = "docker"
timeout = 60
exist = ["blastn"]
test = ["blastn -help"]

[platform]
os = "linux,darwin"
arch = "amd64,arm64"
container = "required"

[meta]
domain = "bioinformatics"
category = "sequence-alignment"
summary = "BLAST+ wrapper for sequence similarity search."
keywords = ["blast", "alignment", "sequence-search"]

[upstream]
name = "BLAST+"
type = "official"
url = "https://blast.ncbi.nlm.nih.gov/"
homepage = "https://blast.ncbi.nlm.nih.gov/"
version = "2.16.0"
```

## Flow Example

```toml
[package]
name = "qc-flow"
kind = "flow"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/qc-flow"

[command]
name = "taf-qc-flow"

[runtime]
pipe = false
command_mode = false

[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

## Version And Tag Rules

`version` and `release` combine into a version id:

```text
<version>-r<release>
```

For example:

```text
2.16.0-r1
```

Git tags must add a leading `v`:

```text
v2.16.0-r1
```

The image tag must equal the full version ID without an extra `v`:

```text
ghcr.io/taffish/blast:2.16.0-r1
```

With `version = "v0.1.0"` and `release = 1`, the full ID and image tag are `v0.1.0-r1`, the Git tag is `vv0.1.0-r1` and the command is `taf-demo-vv0.1.0-r1`. Query with `taf info demo vv0.1.0-r1`; argument parsing strips only one leading `v`.

Map `taffish:app` in the interface file as follows:

| Interface field | Project source |
| --- | --- |
| `repository` | `[repository].url` |
| `appName` | `[package].name` |
| `command` | `[command].name` |
| `version` | Full ID `<version>-r<release>`, not the Git tag |

`[package].release` identifies a packaging release. `taffish:revision` identifies a description revision for that full version. Start the first official description of each new full version at revision 1. For external catalog corrections alone, increment the description revision without changing the package release or published tag. See [App interfaces](app-interfaces.en.md).

## Common Errors

- `command.name` does not start with `taf-`.
- `repository.url` points to an old organization or wrong repository.
- `release` is written as a string instead of an integer.
- `main` is not a `.taf` file.
- `docs/help.md` is missing.
- Dockerfile path is wrong.
- Container image tag does not match `<version>-r<release>`.
- A containerized app has no `[smoke]` section.
- `[smoke]` still contains a default `TODO` placeholder.
- A flow uses `[[taf: ...]]`, but `[dependencies]` is missing or version-mismatched.
- `[upstream]` is used for the app's own GitHub repository instead of the original wrapped software.
