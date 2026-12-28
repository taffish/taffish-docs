# TAFFISH App Developer Guide

[English](app-developer-guide.en.md) | [中文](../zh/app-developer-guide.cn.md)

This guide follows TAFFISH 0.13.2 from scaffolding to post-release checks. Check your local version with `taf --version`.

Local development does not require membership in the official organization. Replace the example `taffish` repository and image addresses with ones you control. Contact the maintainers for official Hub review; pushing a tag to your own repository does not list the app in the official Hub.

This is the general app lifecycle guide. Exact field semantics live in the
[`taffish.toml` Specification](taffish-toml-spec.en.md). Dockerfile, GHCR, and
smoke details live in [Containerized App Best Practices](container-apps.en.md).
Official Hub curation checklists live in the
[Official taf-app Curation Guide](taf-app-curation-guide.en.md). When something
fails, start with [Troubleshooting](troubleshooting.en.md).

## Table Of Contents

- [Development Goals](#development-goals)
- [Choosing An App Type](#choosing-an-app-type)
- [Creating A Project](#creating-a-project)
- [Project Structure](#project-structure)
- [Writing `taffish.toml`](#writing-taffishtoml)
- [Writing `src/main.taf`](#writing-srcmaintaf)
- [Parameter Design And `@:` Blocks](#parameter-design-and--blocks)
- [Writing Help Documentation](#writing-help-documentation)
- [From Interface Template To Ready](#help-v1)
- [Containerized Tool Apps](#containerized-tool-apps)
- [Flow Apps And Dependencies](#flow-apps-and-dependencies)
- [Local Check And Run](#local-check-and-run)
- [Build](#build)
- [Publish](#publish)
- [Post-Publish Checks](#post-publish-checks)
- [Version Maintenance](#version-maintenance)
- [Pre-Publish Checklist](#pre-publish-checklist)

## Development Goals

A good TAFFISH app should have:

- A clear package name and command name.
- A stable version and release number.
- A runnable `src/main.taf`.
- Human-readable `docs/help.md` and, for publication, a valid English `docs/interface.cwl`.
- If it uses a container, an image tag aligned with the TAFFISH version id.
- If it uses a container, real `[smoke]` checks instead of the default TODO placeholders.
- Optional `[meta]` metadata when it is intended for public Hub discovery.
- If it wraps third-party bioinformatics software, `[upstream]` metadata where possible.
- If it is a flow, accurate `[dependencies]`.
- A versioned command checked with `taf check`, built with `taf build` and tested locally.
- A verifiable release repository and tag when submitting to the Hub.

## Choosing An App Type

### Tool App

Choose `tool` when the app mainly wraps one upstream tool.

A tool app usually:

- Has `kind = "tool"`.
- Uses `<taf-app:shell>` or `<taf-app:container:...>`.
- Uses `runtime.pipe = true`.
- Uses `runtime.command_mode = true`.
- Exposes a command that behaves like a normal CLI tool.
- Can automatically run a user-provided command inside the same app runtime
  when the first runtime argument is not option-like.

### Flow App

Choose `flow` when the app combines multiple taf apps into a workflow.

A flow app usually:

- Has `kind = "flow"`.
- Uses `<taffish>`.
- Calls other apps through `[[taf: ...]]`.
- Declares dependencies in `[dependencies]`.
- Uses `runtime.pipe = false`.
- Uses `runtime.command_mode = false`.

Basic rule:

- If you are wrapping one executable, choose tool.
- If you are composing multiple taf apps, choose flow.
- If you need both an upstream tool and a multi-step workflow, usually wrap the upstream tool as a tool app first, then compose it with a flow.

## Creating A Project

Choose one example and run it from the parent directory. `taf new` will not overwrite an existing directory.

Flow (also the default without `--flow`):

```sh
taf new my-flow --flow
```

Tool without an image:

```sh
taf new my-tool --tool
```

Tool with a Dockerfile and an image build workflow (add `--no-actions` to omit the workflow):

```sh
taf new my-tool --tool --docker \
  --version 0.1.0 \
  --release 1 \
  --license Apache-2.0 \
  --repo https://github.com/taffish/my-tool
```

`--repo` sets only the project repository. Changing the repository owner leaves the default image in this example at `ghcr.io/taffish/my-tool:0.1.0-r1`. Add `--image` alongside `--docker` to specify your own image address.

Tool reusing an existing image (omit `--docker`):

```sh
taf new my-tool --tool --image ghcr.io/taffish/my-tool:0.1.0-r1
```

This generates an image reference and smoke metadata without a Dockerfile or image build workflow. For either container project, replace the sample `echo` in the main file with a real command, and match its static image reference to `[container].image`. Before `taf check` or `taf build`, make sure the image tag matches `<version>-r<release>` from `[package]` and replace the `[smoke]` `TODO` placeholders with real checks, even when reusing an image. If you build the image, adapt the sample Dockerfile too. The only supported `--license` template is Apache-2.0. Review upstream redistribution terms separately.

## Project Structure

Typical structure:

```text
my-tool/
  .gitignore
  release.md
  taffish.toml
  src/
    main.taf
  docs/
    help.md
    interface.cwl          # TAFFISH 0.13.0+
  target/
    .gitkeep
  README.md
  LICENSE
```

Docker projects also include (workflow enabled by default):

```text
my-tool/
  docker/
    Dockerfile
  .github/
    workflows/
      build-image.yml
```

Important files:

- `taffish.toml`: app metadata, runtime behavior, dependencies, container info, smoke checks, platform constraints, and upstream metadata.
- `src/main.taf`: TAFFISH source code.
- `docs/help.md`: help text shown by the built command.
- `docs/interface.cwl`: starting with TAFFISH 0.13.0, `taf new` creates a CWL v1.2 template for the public wrapper of a tool or flow. Describe its inputs, outputs, basic usages and examples. Set `taffish:status` to `ready` when the description meets the profile. [App project specification](https://github.com/taffish/taffish/blob/main/docs/standards/en/taffish-project-spec.md)
- `target/`: generated command wrappers and frozen snapshots.
- `docker/Dockerfile`: image definition for containerized tool apps.
- `.github/workflows/build-image.yml`: image build workflow.
- `release.md`: ignored local draft for publish message and GitHub Release notes.

The linked `main` branch may differ from your installed version. Consult `docs/standards/en/taffish-project-spec.md` in the matching Core source tree. Keep `release.md` out of Git. Only `taf publish --release` uses it.

## Writing `taffish.toml`

Minimal tool example:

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

Minimal flow example:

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

`[repository].url` should be the canonical GitHub repository for the TAFFISH app.
Do not put a Gitee or internal mirror URL here for official Hub packages.
Since TAFFISH `0.2.0`, mirrors are handled through local `taf` runtime config,
where `[[source.rewrite]]` can rewrite the canonical URL during install.

Recommended discovery metadata:

```toml
[meta]
domain = "bioinformatics"
category = "sequence-clustering"
summary = "CD-HIT wrapper for clustering biological sequences."
keywords = ["cd-hit", "clustering", "sequence-identity"]
```

`[meta]` is optional for local development, but public Hub apps should provide
it when useful. It improves Hub search, filtering, and app detail pages.

Recommended upstream metadata:

```toml
[upstream]
name = "CD-HIT"
type = "github"
url = "https://github.com/weizhongli/cdhit"
homepage = "https://github.com/weizhongli/cdhit"
repository = "weizhongli/cdhit"
version = "4.8.1"
license = "GPL-2.0"
citation = "Fu et al. 2012"
doi = "10.1093/bioinformatics/bts565"
pmid = "23060610"
```

`[upstream]` describes the original software being wrapped. It is not the TAFFISH app repository.
For bioinformatics tools, include verified scholarly attribution when available:
`citation` and `doi` are recommended, and `pmid` is useful when the canonical
paper is indexed in PubMed. Leave these fields out rather than guessing.

For new public releases, keep discovery and upstream metadata in
`taffish.toml`. If an already published immutable release only needs display
metadata corrected or existing upstream attribution metadata supplemented,
official index maintainers can use `metadata-overrides.toml` instead of
publishing a new app release.

See [`taffish.toml` Specification](taffish-toml-spec.en.md) for the full field reference.

## Writing `src/main.taf`

Tool apps usually use `<taf-app:...>`:

```taf
<taf-app:shell>
my-tool ::*ARGV*::
```

Containerized tool app:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

These examples assume the `taf-my-tool` alias is installed and active. First, forward options through the thin wrapper:

```sh
taf-my-tool -- --help
taf-my-tool -- --input sample.fa --output result.txt
```

These option-like calls use the default body in `src/main.taf`. But tool apps
also have automatic command mode:

```sh
taf-my-tool my-tool --help
taf-my-tool helper-command --help
```

For `<taf-app:...>`, after wrapper options are removed, a first argument that is nonempty after trimming spaces and tabs and does not start with `-` selects command mode. The arguments are joined with spaces and replace the default body. `--` only ends wrapper option parsing. For positional input use `taf-my-tool my-tool sample.fa`, not `taf-my-tool -- sample.fa`. The `[runtime]` fields `pipe` and `command_mode` are declarations, not switches for this behavior. `::*ARGV*::` expands to shell text and does not guarantee arbitrary argument boundaries.

Preview `taf-my-tool -- --help` with `taf-my-tool --compile --help`. Omit the launcher’s separator in compile previews and inline Flow calls; keep any `--` that belongs to the upstream program. See [wrapper calls](taf-script-tutorial.en.md#wrapper-calls) for paths with spaces across shell layers.

Flow apps usually use `<taffish>`:

```taf
<taffish>
[[taf: taf-fastqc-v0.12.1-r1 fastqc sample.fq]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc .]]
```

Parameters use `::...::`:

```taf
<taf-app:shell>
my-tool --threads ::(--/-t)threads=4:: --input "::!(--/-i)input::"
```

Advice:

- Keep parameter names stable after release.
- Tool apps should preserve upstream tool arguments where reasonable.
- Flow apps should use exact versioned commands, such as `taf-fastqc-v0.12.1-r1`.
- Avoid cramming complex shell logic into one line.

## Parameter Design And `@:` Blocks

TAFFISH parameter design is more than string concatenation. For tool apps, the parameter system exposes an upstream CLI through a stable taf command. For flow apps, `@:` block parameters are especially important because they can package a step's low-level tool arguments into one reusable and extensible domain step parameter.

Ordinary parameters are good for direct user input:

```taf
ARGS
<!(--/-i)input>
<(--/-o)output>
  result.tsv
<(--/-t)threads>
  4

RUN
<taf-app:shell>
my-tool --input "::input::" --output "::output::" --threads "::threads::"
```

The double quotes preserve ordinary spaces, not all shell metacharacters. The Flow below assumes simple paths without spaces or shell metacharacters. Supplied argument blocks encode each token; do not quote the whole block. If a child then joins arguments as command text, verify the count, order and values at the final receiver.

`@:` block parameters are good for providing one step's advanced append-only
argument slot:

```taf
ARGS
<!(--/-i)input>
<(--/-o)outdir>
  qc
<(--/-t)threads>
  4

<(@:)fastqc-step>

<(@:)multiqc-step>

RUN
<taffish>
mkdir -p ::outdir:: || exit 1
[[taf: taf-fastqc-v0.12.1-r1 fastqc --threads ::threads:: --outdir ::outdir:: ::input:: ::(@:)fastqc-step::]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc --outdir ::outdir::/multiqc ::outdir:: ::(@:)multiqc-step::]]
```

In this example:

- `input` and `outdir` are flow domain parameters.
- `threads` is a common top-level flow parameter.
- `fastqc-step` and `multiqc-step` are empty slots by default.
- Native low-level tool arguments are appended only when the user explicitly
  passes `@fastqc-step: ... @:` or `@multiqc-step: ... @:`.

This keeps the flow logic clear: ordinary users control stable domain
parameters, while advanced users can append native low-level tool arguments at a
specific step when needed.

Inside an `ARGS` body, prefer `::name::` for ordinary parameter references. `@name` and `@{name}` also work, but are better suited for default-expression composition, such as `::(--/-p)prefix=out-@{input}::`.

Advice:

- Expose stable domain parameters such as `input`, `outdir`, `genome`, and `threads`.
- Use `(@:)step-name` to provide an empty advanced append-only slot for one
  tool-call step.
- In formal flows, each real `[[taf: ...]]` call site that affects results,
  resource use, or major report content should have a corresponding
  `::(@:)step-name::` advanced parameter entry point.
- If the same taf app is called multiple times, split block names by call site,
  such as `salmon-index-step` and `salmon-quant-step`, instead of using one
  broad app-level block for several steps.
- `::(@:)step-name::` expands to nothing by default; do not prefill it in source
  code, templates, shell variables, or helper scripts.
- Default tool arguments that belong to the flow should be written directly in
  the command body and documented as normal behavior.
- The default flow path should remain complete without any `@step:` arguments;
  `@:` is an advanced extension entry point, not a required normal-use
  parameter.
- User-supplied step parameters should be recorded in `commands.sh`,
  `run.manifest.json`, or equivalent provenance.
- Avoid renaming released parameters; add compatible new parameters instead.

## Writing Help Documentation

`docs/help.md` is required. After `taf build`, run this command from the project root to display the help from the snapshot without installing the app:

```sh
target/taf-my-tool-v0.1.0-r1 --help
```

Recommended content:

- App summary.
- Upstream software source.
- Common usage examples.
- Parameter descriptions, including domain parameters and `extra` arguments exposed through `@:` blocks.
- Input and output description.
- Container image notes.
- Version information.
- Citation instructions.
- License notes.

Help appears directly in the terminal. Use plain text without Markdown headings or fences for official projects. For example:

```text
my-tool — A TAFFISH wrapper for My Tool.

Usage:
  taf-my-tool-v0.1.0-r1 --input sample.fa --output result.txt
```

<a id="help-v1"></a>
## From Interface Template To Ready

For both tools and flows, `taf new` generates `docs/interface.cwl` describing the wrapper users invoke. It is not an executable CWL workflow or a replacement for `--help`.

**Practice offline validation.** Run this from the **source root of the matching Core version**. It replaces only the fresh template in a temporary directory, using a fixture with the same identity:

```sh
(
  set -e
  repo=$PWD
  work=$(mktemp -d)
  cd "$work"
  taf new contract-demo --tool --version 0.1.0
  cd contract-demo
  taf check
  cp "$repo/test/taf-project/interface-v1.cwl" docs/interface.cwl
  taf check
)
```

The first check should report an unfinished template; the second should accept a `ready` description. The fixture describes a fictional counter that the scaffold does not implement. Do not publish this exercise. For multi-entry and flow examples, see `docs/standards/examples/greetings.cwl` and `counter-flow.cwl` in the same source tree.

**Describe your own project:**

1. Keep one self-contained UTF-8 JSON document with CWL v1.2, `taffish:profile = help-v1` and `taffish:baseLanguage` set to `en`. Write titles, prose and examples in English. Match `repository`, `appName`, `command` and `version` under `taffish:app` to the project, including `-rN` in the version.
2. Inventory public operations. Record the basis and sources in `taffish:entryBasis` and `taffish:evidence`. Start `baseCommand` with the wrapper command. Describe dispatch, inputs, outputs, bindings, defaults, constraints, results, streams and side effects per entry. Describe the flow's own entry and forwarding slots, not a copy of its dependencies' options.
3. Write each input's `doc` in order: `Purpose:`, `Value:`, `If omitted:`, `Conditions:`, `Example:`. Give each entry at least one `basic` scenario. Each `basic` scenario needs at least one `complete` example that satisfies types, hard rules and stdin requirements. Verify omitted arguments, explicit overrides and actual outputs.
4. The defaults are `template` for `taffish:status` and `unknown` for `taffish:entryCoverage`. Declare `partial` coverage and specific gaps where applicable. Partial coverage can be `ready` but does not waive required content. When finished, set the status to `ready`, run `taf check` again and test the documented examples.

Validation only checks the static description. See `docs/standards/en/help-v1-examples.md` in the matching source tree for detailed fields and examples, and [App interfaces](app-interfaces.en.md) for inspecting and updating installed descriptions.

## Containerized Tool Apps

Use containers when a tool has complex system packages, compiled dependencies, or bioinformatics runtime requirements.

For a project that builds its own image, use the configuration below. To reuse an existing image, omit `dockerfile` and `build_platforms` but keep `image` and `[smoke]`:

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

Minimal entry point:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

Requirements:

- Image tag should match `<version>-r<release>`.
- If you build your own image, version the Dockerfile and any image build workflow in the app repository.
- GHCR package should be public so users can pull it.
- `[smoke]` should contain real checks that prove the expected executable exists and a minimal command can run.

`taf check` validates `[smoke]` structure and rejects the default `TODO`
placeholders. It does not run smoke commands locally. The public Hub/index runs
smoke checks after the image is available. Required failures block a new version; advisory backend failures remain visible in the report.

This section only shows the minimal shape. Dockerfile design, runtime mounts,
GHCR visibility, local Docker/Podman testing, and smoke details live in
[Containerized App Best Practices](container-apps.en.md). For official Hub app
curation, also use the [Official taf-app Curation Guide](taf-app-curation-guide.en.md).

## Flow Apps And Dependencies

Flow apps call other apps through `[[taf: ...]]`:

```taf
<taffish>
[[taf: taf-trim-v1.0.0-r1 trim sample.fq]] || exit 1
[[taf: taf-align-v2.0.0-r1 align sample.trimmed.fq]]
```

Dependencies should be declared in `taffish.toml`:

```toml
[dependencies]
taf-trim = "1.0.0-r1"
taf-align = "2.0.0-r1"
```

If the same flow requires multiple versions of one app:

```toml
[dependencies]
taf-align = ["2.0.0-r1", "2.1.0-r1"]
```

This means both versions are required. It does not mean alternatives.

See [Flow And Dependencies Guide](flow-dependencies.en.md).

## Local Check And Run

Check the project:

```sh
taf check
```

Compile the current project:

```sh
taf compile -- --input sample.fa
```

Once `sample.fa` and the runtime are available, run the project. If you need to build an image first, use the next example instead:

```sh
taf run -- --input sample.fa
```

To build the image locally, `[container]` must declare both `image` and a `dockerfile` pointing to an existing file. Use the same backend for the build and the test run:

```sh
taf build --image --backend docker
taf run --backend docker -- --input sample.fa
```

Since 0.13.2, `taf run --backend docker` passes the request through every automatically compiled `[[taf: ...]]` call, even if the parent Flow has no container. Tags including `container` (even `<podman/container:...>`) use Docker or fail compilation if unavailable. Tags naming only specific backends select the first available in declaration order. For example, `<taf-app:podman:...>` still uses Podman, but a deeper `<container:...>` still receives the Docker request.

Handwritten shell calls do not participate in this propagation. Without an explicit request, each compilation reads the environment at that point. `taf run -- --backend docker` passes `--backend docker` to the App. Neither `taf compile` nor an MCP preview pins the backend for subsequent child compilation.

After a command wrapper is installed, or when compiling directly with
`taffish`, use `TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` to force
generic container tags at runtime:

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile --help
```

This does not override explicit backend tags. During local project runs,
`taf run --backend ...` has priority over the environment variable.

When testing pipes, capture stdout and stderr separately. In 0.13.2, `taf run` passes piped input and both output streams through byte for byte; terminal input still reads as EOF. Generated scripts send automatic pull progress to stderr and stop before starting the container on a [failed pull](troubleshooting.en.md#ghcr-image-pull-fails).

If the local image is available in only one backend, use the temporary selection above. Pin a backend in `src/main.taf` only if the app actually requires it:

```taf
<taf-app:podman:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

If the app is portable but has backend-specific runtime requirements, keep the
generic `container` tag and use TAFFISH `0.9.0` structured runtime arguments:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-tool ::*ARGV*::
```

Use this for app implementation needs. For example, GPU access required by the
wrapped tool should be declared in the app source. Use
`TAFFISH_DOCKER_RUN_ARGS`, `TAFFISH_PODMAN_RUN_ARGS`, or
`TAFFISH_APPTAINER_RUN_ARGS` only for local machine, site, platform, or one-off
runtime policy that is not part of the app itself.

Common checks:

- Required `taffish.toml` fields.
- The file named by `[package].main` (by default `src/main.taf`) exists and can be parsed.
- `docs/help.md` exists.
- With TAFFISH 0.13.0 or later, `taf check` validates a present `docs/interface.cwl` offline. A legacy project can pass without it, and a valid template can pass while awaiting author input.
- If the project declares `[container].dockerfile`, the file exists.
- Container image tag matches current version and release.
- Flow dependencies are declared.

## Build

To build just the versioned launcher and snapshot without building an image, use the following command. This works for non-container projects and projects that reuse an image with `taf new ... --image` alone:

```sh
taf build
```

If the project declares both `[container].image` and `[container].dockerfile`, you can also build the image and launcher together:

```sh
taf build --all --backend docker
```

`taf build --image` builds only the image, leaving the launcher unchanged. Both this command and `taf build --all` fail without `[container].dockerfile`. Both accept `--backend docker` or `--backend podman`.

Build artifacts:

```text
target/taf-my-tool-v0.1.0-r1
target/.taf-my-tool-v0.1.0-r1/
```

0.13.2 writes the temporary script for `taf run` and the launcher generated by `taf build` as UTF-8. Commands use a frozen snapshot. Rerun `taf build` after changing source or documentation; matching artifacts are reused. For a Flow, 0.13.2 leaves `taffish.toml` untouched if the [dependency commands and versions](taffish-toml-spec.en.md#dependencies) match. Otherwise review the rewritten section. Before rebuilding with older Linux/LispWorks builds, back up manifests containing non-ASCII text. If truncated, [restore a known good copy](troubleshooting.en.md#flow-manifest) first.

Upgrade all three core commands together. Standard launchers can stay in place if `TAFFISH` or `PATH` selects the new compiler. Regenerate [previously exported shell scripts](troubleshooting.en.md#old-output). For the thin tool with a completed interface, compare the snapshot and check version, wrapper help, compiled text and upstream help separately:

```sh
cmp docs/interface.cwl target/.taf-my-tool-v0.1.0-r1/docs/interface.cwl
target/taf-my-tool-v0.1.0-r1 --version
target/taf-my-tool-v0.1.0-r1 --help
target/taf-my-tool-v0.1.0-r1 --compile --help
target/taf-my-tool-v0.1.0-r1 -- --help
```

## Publish

From the app project root, run `taf check`. Proceed only if it passes, `docs/help.md`
is present, and `[repository].url` points to the intended repository. For a containerized
app, verify that the existing image is accessible or your own image builds successfully.
Make sure `[smoke]` contains real checks, not scaffold placeholders.
Stop if an existing tag points to a different commit or
an existing Release conflicts with what you intend to publish.

With TAFFISH 0.13.0 or later, every `taf publish` requires a valid, `ready`
`docs/interface.cwl` in the commit to be published, including tag-only releases.
Match the package name, command, repository and full version (for example,
`1.2.3-r2`) to `taffish.toml`. Partial coverage is accepted when declared.

Publish to a GitHub repository. Check that the root `LICENSE` contains real license text and review the proposed files. Inside a Git worktree, the first command below must identify the App root containing `taffish.toml`. If it finds only a parent repository, stop and prepare a separate App repository. Outside any worktree, a real publish can initialize a repository.

```sh
git rev-parse --show-toplevel
git status --short --untracked-files=all
git ls-files -- target/ release.md
```

Only `.gitkeep` should be tracked under `target/`. Do not track `release.md`. Adding files to `.gitignore` does not untrack them. The preview checks the planned content; publishing and resuming also check the actual commit. Preview a tag-only publish with:

```sh
taf publish --dry-run
```

**Choose the release channel.** The version need not sort above all previous tags. Choose a prerelease only for a preview:

| What do you want to publish? | Options | Result on GitHub |
| --- | --- | --- |
| A new recommended release | `--release` (or `--release --latest`) | The new release becomes Latest. |
| A preview for testers | `--release --pre` | A prerelease, not Latest. |
| A maintenance release that should not become Latest | `--release --no-latest` | A regular release, not marked Latest. |
| A tag without a GitHub Release | Omit `--release` and the channel flags | The tag is pushed; Latest does not change. |

Use at most one of `--latest`, `--pre` and `--no-latest`. On an older installation,
check `taf --version` and `taf publish --help` for supported options.
If you use `--release`, edit the Git-ignored `release.md`: the first line supplies
the summary for the publish commit, and the full file becomes the GitHub Release
notes. Since 0.8.1, the first-line placeholders `TODO` and `TODO: release summary`
are rejected; the word `todo` inside a real summary is fine.

**Preview the exact command you intend to run.** By default, TAFFISH publishes the
App source. To publish a new recommended release, first run:

```sh
taf publish --release --dry-run
```

A dry run may query the remote. Check the repository, remote check status, tag, channel, proposed files and build setting. A preview does not build, commit, tag, push or create a GitHub Release.

To also build the local command wrapper and snapshot before creating the release commit, add `--build` to both the preview and the publish command. This option does not build a container image.
Include `--pre` for a prerelease or `--create-repo --public` when authorized to create a missing public repository. Actual repository creation also configures immutable releases and the release-tag ruleset by default. Check administrative permissions first.

**Publish only after checking the plan.** Keep all selected options and replace
`--dry-run` with `--yes`. For the recommended release above:

```sh
taf publish --release --yes
```

**After a failure, check the [publish journal](troubleshooting.en.md#publish-retry).** A dry run neither writes a journal nor reserves the tag.

- If a new `--yes` publish in 0.13.2 fails its initial repository check, it creates no transaction. Check the URL and permissions, correct the options and preview again.
- An existing transaction, including one from 0.13.1, requires the same repository, options and `release.md` even if `commit` is empty. Preview without `--yes`, then resume with the original command after review.
- In the same TAFFISH user home, a second concurrent `--yes` for the same repository and tag stops with `[publish:conflict]` before reading the journal. Wait for the first command and check its result. Leave the lock file in place.

A retry skips matching steps and stops on a conflicting commit, tag or Release. Retrying a completed release does not republish it or take Latest back from a later release. A published tag does not mean the image build succeeded or the Hub Index accepted the version.

## Post-Publish Checks

After publishing:

```sh
git tag
git status
git remote -v
```

On GitHub:

- Check that the release tag exists.
- If you use an image build workflow, check that GitHub Actions built the image successfully.
- If you use GHCR, check that the package is public.
- Check the `taffish-index` report if a new containerized version is not accepted; smoke or digest gates may have failed.
- Check that the package appears in the index after the next run and is visible on [TAFFISH Hub](https://taffish.github.io/en/).

After the index updates:

```sh
taf update
taf search my-tool
taf info my-tool 0.1.0-r1
taf install --dry-run my-tool 0.1.0-r1
```

Use the full version so you do not check the default by mistake. Inspect the source commit, image and interface record. An installation preview does not prove installation works. For private testing before publication, use a local project instead:

```sh
taf install --from /path/to/my-tool
taf list
taf which taf-my-tool-v0.1.0-r1
```

`taf install --from` checks the local project, copies the working tree into the
selected TAFFISH home, builds the versioned command wrapper, and records the
origin as `[local-project] <PROJECT-ROOT>`. It does not require `taf update`
and does not auto-install dependencies or prove an indexed interface record exists.

## Version Maintenance

TAFFISH uses:

```text
version = "0.1.0"
release = 1
version_id = "0.1.0-r1"
tag = "v0.1.0-r1"
```

Increase `release` when:

- TAFFISH wrapper logic changes.
- Dockerfile packaging changes.
- Help documentation changes.
- App metadata changes.
- Upstream version stays the same but TAFFISH packaging changes.

Increase `version` when:

- Upstream software version changes.
- A flow's main feature version changes.
- App behavior changes in a way users should notice.

Never overwrite published tags. To change packaged files, publish a new packaging version, for example `0.1.0-r2` after `0.1.0-r1`. Update the interface identity and start `taffish:revision` at 1 for that new version's first official description. For a correction only to the external catalog description, keep the full version, increment the description revision and leave the published package and tag unchanged.

## Pre-Publish Checklist

Before publishing, confirm:

- [ ] `taffish.toml` has correct `name`, `version`, `release`, and `repository.url`.
- [ ] `command.name` starts with `taf-`.
- [ ] `src/main.taf` can be parsed by `taf check`.
- [ ] `docs/help.md` is updated.
- [ ] For TAFFISH 0.13.0 or later, the release commit contains a valid, `ready` `docs/interface.cwl` for this App and its full packaging version.
- [ ] If intended for public Hub discovery, `[meta]` contains useful domain, category, summary, and keywords.
- [ ] For a tool app, upstream source is recorded in `[upstream]` where possible.
- [ ] For scholarly bioinformatics tools, `[upstream]` includes verified `license`, `citation`, `doi`, and optionally `pmid`.
- [ ] For a containerized app, the image tag matches `<version>-r<release>`.
- [ ] For a containerized app, `[smoke]` has real `exist` or `test` checks and no `TODO` placeholders.
- [ ] The selected backend can access any reused image. For a local image build, use the same backend for the build and `taf run --backend ...`.
- [ ] If testing a private app before public release, `taf install --from <PROJECT-DIR>` works from the project root or a child directory.
- [ ] For a flow app, `[dependencies]` matches `[[taf: ...]]`.
- [ ] `taf run` passes locally.
- [ ] `taf build` passes, or `taf build --all` passes with an image and Dockerfile declared.
- [ ] For a GitHub Release, `release.md` has a real first-line summary and release notes.
- [ ] `taf publish` was previewed with `--dry-run` and the intended channel and build options.
- [ ] After publishing, GitHub Actions and Hub index are checked.
