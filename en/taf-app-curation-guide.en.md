# Official taf-app Curation Guide

[English](taf-app-curation-guide.en.md) | [中文](../zh/taf-app-curation-guide.cn.md)

This guide helps TAFFISH Hub maintainers check whether an App is ready for
publication and indexing. Start new projects with `taf new` from TAFFISH 0.13.2.
Complete the metadata, help and tests in the generated template. Treat `augustus`
as an early example and follow the current template for new work.

For fields, see the [`taffish.toml` specification](taffish-toml-spec.en.md).
For image builds, see [Containerized App Best Practices](container-apps.en.md).
For earlier versions, see [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/taf-app-curation-guide.en.md) and [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/taf-app-curation-guide.en.md).

## Table Of Contents

- [Scope](#scope)
- [Recommended Workflow](#recommended-workflow)
- [Treat `taf new` As The Boundary](#treat-taf-new-as-the-boundary)
- [`taffish.toml`](#taffishtoml)
- [`src/main.taf`](#srcmaintaf)
- [`docker/Dockerfile`](#dockerdockerfile)
- [`docs/help.md`](#docshelpmd)
- [`docs/interface.cwl`](#docsinterfacecwl)
- [`README.md`](#readmemd)
- [`release.md`](#releasemd)
- [Smoke Design](#smoke-design)
- [Version And Release Policy](#version-and-release-policy)
- [Pre-Publish Checks](#pre-publish-checks)
- [Post-Publish Checks](#post-publish-checks)
- [Things Not To Do](#things-not-to-do)
- [Augustus Template Notes](#augustus-template-notes)

## Scope

An official taf-app should:

- Put an upstream tool into a portable, indexable, verifiable TAFFISH package.
- Let users run the upstream tool through a stable `taf-xxx` command.
- Let the Hub index record source commit, container digest, platforms, and
  smoke/trust status.
- Let maintainers and AI clients understand the app's purpose, entry point,
  container, and checks.

An official taf-app should not redesign the upstream tool's CLI. Usually the
best wrapper is thin: provide a consistent entry point, container runtime,
help text, version metadata, and smoke gate, while leaving domain behavior to
the upstream tool.

## Recommended Workflow

Start from `taf new`:

```sh
taf new my-tool --tool --docker \
  --version 1.0.0 \
  --release 1 \
  --repo https://github.com/taffish/my-tool
```

The example is for a tool with its own image. Use `taf new my-tool --tool` for a tool without an image or `taf new my-flow --flow` for a flow. Choose one scaffold and replace repository and image addresses with authorized targets. For a flow, verify full dependency versions, public parameters and results; skip tool-specific image steps.

Then polish in this order:

1. Read upstream documentation and identify the main command, helper commands,
   version policy, recommended installation path, license, and canonical
   citation when available.
2. Design the Dockerfile so the image contains commands needed by real
   workflows, not only the primary executable.
3. Design `src/main.taf`, preferably as a thin wrapper.
4. Polish `taffish.toml`, especially image, upstream, and smoke metadata.
5. Write terminal help in `docs/help.md` and an English `docs/interface.cwl` matching observations from the same version.
6. Write `README.md` for installation, usage, container contents, and maintainer
   checks.
7. Write `release.md` so `taf publish --release` produces accurate release
   notes.
8. Run local checks, container smoke checks, and publish dry-run.
9. After publishing, wait for image build and inspect index reports.

## Treat `taf new` As The Boundary

The `taf new` output is not just a draft. It is the structural contract expected
by current tools.

Files maintainers usually edit:

```text
taffish.toml
src/main.taf
docker/Dockerfile
README.md
docs/help.md
docs/interface.cwl
release.md
```

Files maintainers usually leave alone:

```text
.github/workflows/build-image.yml
.gitignore
target/
LICENSE
```

Exceptions:

- When an existing app is creating a new immutable version/release successor and
  its Action is confirmed to be an older standard template, the same app update
  may sync `.github/workflows/build-image.yml`. Generate a fresh canonical
  workflow with the current `taf new` in an isolated temporary directory.
  `cellpose` may be used as a same-source reference only when it is byte-identical
  to that fresh template under `cmp`.
- Sync the Action only as a byte-for-byte whole-file copy. Record the old,
  canonical, and final SHA256 values and use `cmp` to prove that the final file
  exactly matches the canonical source. Do not hand-write, excerpt, merge,
  reformat, or apply app-specific follow-up edits. With this evidence, the Action
  can enter the same `taf publish`; it does not require a separate Action commit.
  Stop and report instead of overwriting when references differ or the existing
  workflow is customized, has uncommitted changes, is missing, or is damaged.
- If the license actually changes, update both `LICENSE` and `taffish.toml`.
- Regenerate artifacts with `taf build`. Keep verification records; at handoff leave only the regular file `.gitkeep` in `target/`.

## `taffish.toml`

`taffish.toml` is the core app metadata. Be conservative: use only fields that
`taf`, Hub, and the index builder explicitly understand.

Suggested structure for a fictional tool. Replace sample metadata before publishing; omit unverified citation fields:

```toml
[package]
name = "my-tool"
kind = "tool"
version = "1.0.0"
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

[container]
image = "ghcr.io/taffish/my-tool:1.0.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"

[meta]
domain = "bioinformatics"
category = "sequence-analysis"
summary = "Report sequence length and GC content for each FASTA record."
keywords = ["my-tool", "fasta", "sequence-length", "gc-content"]

[upstream]
name = "My Tool"
type = "github"
url = "https://github.com/owner/project"
repository = "owner/project"
version = "1.0.0"
license = "Apache-2.0"
citation = "Author et al. YEAR"
doi = "10.xxxx/example"
pmid = "12345678"

[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

Notes:

- `version` is the upstream tool version.
- `release` is the TAFFISH packaging release.
- `[container].image` should match `<version>-r<release>`.
- `[repository].url` is the TAFFISH app repository, not the upstream repository.
- For public Apps, include [discovery fields](taffish-toml-spec.en.md#meta) in `[meta]`. Describe the input and task in one sentence and include keywords for tasks or formats that users would search for. The Hub website uses these fields. Since 0.13.1, local `taf search` also checks them for the recommended release.
- `[upstream]` describes the wrapped software, not the TAFFISH app itself.
- For bioinformatics tools, check upstream docs, the paper page, DOI, or PubMed
  for the canonical citation. Prefer adding `citation` and `doi`; add `pmid`
  when it is available. Do not guess citation metadata.
- For new releases, write `[meta]` and `[upstream]` here; use index-side
  `metadata-overrides.toml` only for display metadata or upstream attribution
  fields on already published immutable records.
- Set `pipe` and `command_mode` to reflect the actual entry. They are declarations, not compiler dispatch switches.
- Do not add fields that current tools do not understand.

## `src/main.taf`

Most containerized tool apps should use a thin wrapper:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:1.0.0-r1>
my-tool ::*ARGV*::
```

This gives users a default entry for option-like calls:

```sh
taf-my-tool -- --help
taf-my-tool -- --input data.txt
```

`--` ends wrapper option parsing but does not disable automatic command mode. With `<taf-app:...>`, if the first runtime argument is nonempty after trimming spaces and tabs and does not start with `-`, all arguments are joined with spaces as a command replacing the body. Name the upstream program explicitly for positional inputs or subcommands. Test spaces and special characters; shell text need not preserve argument boundaries.

When adapting a direct run to a [compile preview or inline Flow call](taf-script-tutorial.en.md#wrapper-calls), omit the launcher’s `--` but keep any `--` belonging to the upstream program. Use a trusted path with spaces to check argument count, order and values at the receiver.

```sh
taf-my-tool my-tool --help
taf-my-tool helper-command --help
```

Notes:

- Prefer `<taf-app:container:...>` so the runtime can select Docker, Podman, or
  Apptainer.
- Use `<taf-app:docker:...>` or `<taf-app:podman:...>` only when a backend must
  be fixed.
- Do not forget automatic command mode: a tool app can expose helper
  executables from the same image without declaring a separate TAFFISH app for
  each one.
- Do not copy large amounts of upstream logic into `.taf` unless you are truly
  unifying parameters or composing steps.
- If the default action would be expensive, use `docs/help.md` to guide users
  toward `-- --help`.

## `docker/Dockerfile`

The Dockerfile should make the upstream tool environment self-contained. It
should not merely do enough to pass smoke checks.

Recommendations:

- Use explicit base image tags.
- Prefer upstream official releases, official binaries, or distribution
  packages.
- Include helper commands used by real workflows.
- Run minimal build-time checks: main help, version, helper help, Python import,
  or equivalent runtime checks.
- Use `--no-install-recommends`; clean apt lists and build caches.
- Prefer multi-stage builds when compilation is needed.
- Do not remove official data, config, or documentation that users may need just
  to reduce image size.

Acceptable tradeoffs:

- Bioinformatics images are often large. Size is acceptable when the image is
  complete, reliable, and explainable.
- If upstream recommends conda, Docker already provides isolation. Prefer direct
  system or Python installation when it is reproducible enough; introduce conda
  only when dependencies are otherwise difficult to reproduce.

## `docs/help.md`

`docs/help.md` is what users see from `taf-xxx --help`. It should read like a
terminal command manual, not a project overview. A user should be able to learn
the basic run path, common options, input requirements, key outputs, and simple
fixed examples from help alone. Longer background, domain rationale, complete
data-format discussion, and maintenance notes belong in README or central docs.
Use plain English text. Give a reproducible small example with inputs, options, outputs, overwrite risks, required resources and mounts. Explain backend availability and alternatives.

Illustrative structure:

```text
taf-my-tool 1.0.0-r1

One-line description.

Usage:
  taf-my-tool [TAF-APP-OPTION]
  taf-my-tool [UPSTREAM-OPTIONS...]
  taf-my-tool -- [UPSTREAM-OPTIONS...]
  taf-my-tool my-tool [UPSTREAM-ARGS...]
  taf-my-tool <COMMAND> [COMMAND-ARGS...]

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               End wrapper options; command mode still applies

Upstream help:
  taf-my-tool -- --help

Default examples:
  ...

Explicit container command examples:
  ...

Container commands:
  ...

Notes:
  ...

Container:
  image: ghcr.io/taffish/my-tool:1.0.0-r1
  supported backends: apptainer, podman, docker

Upstream:
  project:
  source:
  docs:
```

Notes:

- Keep help short, accurate, and copyable.
- Include plain-text URLs for the README, GitHub repository, or detailed manual
  when useful; avoid Markdown link syntax because help is printed directly in
  terminals.
- Explain `--`, because `--help` and `--version` may be handled by the TAFFISH
  wrapper.
- Explain command mode: `taf-my-tool COMMAND ...` runs `COMMAND` inside the same
  container.
- List important helper commands available in the container.
- Do not copy large sections of upstream manuals. Link to upstream docs instead.

## `docs/interface.cwl`

Maintain an English `help-v1` description separately from terminal help for tools and flows. Start with the exercise in the [App Developer Guide](app-developer-guide.en.md), then verify the actual project:

- Check the repository, package, command and full version (here `1.0.0-r1`) under `taffish:app`. Set `taffish:revision` to 1 for the first official description.
- Compare the entry inventory, defaults, forwarding, common combinations, streams, results and side effects with native help and observed behavior from the same version. Verify a flow's own public interface. Include at least one `basic` scenario per entry and at least one `complete` example per `basic` scenario.
- `taf check` validates a present description offline. A legacy project without one or a valid `template` can pass; a wrong version or invalid format cannot. Both previews and real publishes, even tag-only, require a valid `ready` description. Declared `partial` coverage is allowed; document the evidence and gaps. Static validation cannot replace example runs or independent review.

## `README.md`

README is for the GitHub page, human review, and deeper users. It should explain
the package structure more than `docs/help.md`, including background, domain
role, dependency/version choices, upstream/downstream workflows, detailed input
formats, output semantics, resource guidance, troubleshooting, citation/license,
and maintenance checks. Do not put information required for a basic run only in
README; help should still be self-sufficient for normal command-line use.

When preparing an official App README, include both citation elements below.
This applies to third-party and first-party tools and flows. Researchers
choose whether to cite TAFFISH.

- Put the one-line request after the title and short description, before any
  metadata or the first section.
- Keep existing license notices and upstream citations first. End the final
  `## License and Citation` section with `### Citing TAFFISH` and the reference
  below. If there is no such section, end with a standalone `## Citing TAFFISH`.
  Do not use the TAFFISH paper for `[upstream]` metadata.

Example for a containerized tool:

```text
# taf-my-tool

Short description.

> If you use TAFFISH in your research, please [cite the TAFFISH paper](https://doi.org/10.1093/bioinformatics/btag825).

## Installation
taf update
taf install my-tool
taf install my-tool 1.0.0-r1
taf install --from .

## Usage
show help
run upstream command
run explicit container commands

## Package
name / command / version / kind / image

## Container
installed commands
installed libraries
build-time checks

## Upstream
project / source / documentation / release page

## Maintainer Notes
taf check
taf compile -- --help
taf publish --release --dry-run
docker build --check -f docker/Dockerfile .

## License and Citation

Package and upstream licenses; upstream citation where applicable.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
```

Current recommendation:

- Keep official app READMEs in English.
- Put Chinese explanations in central docs or the website instead of mixing
  long bilingual content in every app README.
- Do not promise features that the Dockerfile does not yet provide.

## `release.md`

`release.md` is a local release draft used by `taf publish --release`. It is
usually ignored by git and not committed to the app repository.

Rules:

- The first line becomes part of the publish message.
- The entire file becomes GitHub Release notes.
- The first line must not be the default TODO placeholder.
- The first line should describe the real change in this release.

Initial release example:

```md
# Publish My Tool 1.0.0 as a TAFFISH app

This release packages My Tool 1.0.0 as `taf-my-tool`.
```

Packaging fix example:

```md
# Fix My Tool 1.0.0 smoke metadata

This release updates TAFFISH smoke metadata without changing the upstream
My Tool version.
```

Important principles:

- App releases describe app changes.
- If a failure comes from an index bug, do not bump the app release only to work
  around that bug.
- Do not overwrite published tags. If the app itself needs a fix, increment
  `release`.

## Smoke Design

Smoke is the core public index gate. It is not a full test suite. It cheaply
proves that:

- The container image can be pulled and inspected for digest/platform metadata.
- Key commands exist in `PATH`.
- The main command can start and print help or version.
- Key runtime dependencies can be imported or executed.
- The smoke container can pass without network access.

Recommended example:

```toml
[smoke]
backend = "docker"
timeout = 120
exist = ["my-tool", "helper-command", "python"]
test = ["my-tool --help", "my-tool --version 2>&1 | grep -F '1.0.0' >/dev/null", "helper-command --help", "python -c \"import my_tool\""]
```

In TOML basic strings, `\"` is valid and should parse to a normal double quote.
For easier shell review, this is also fine:

```toml
test = ["python -c 'import my_tool'"]
```

Notes:

- The current `taf` project parser expects arrays to be written on one line, so
  do not split `exist` or `test` into multi-line TOML arrays in app projects.
- Put command names in `exist`, not complex shell fragments.
- Put short commands in `test`; do not require network, large data, or
  credentials.
- Make version checks precise, but not so fragile that a harmless upstream
  banner change breaks indexing.
- For Python/R/Perl environments, import checks are valuable.
- For images with upstream helper scripts, include important scripts in smoke.
- `taf check` validates smoke metadata but does not run containers. Real smoke
  execution belongs to Hub/index automation.

## Version And Release Policy

Version ids have this shape:

```text
<upstream-version>-r<taffish-release>
```

Keep the same app release when:

- Only the index, `taf`, website, or documentation system is fixed.
- Only the index action is re-run.
- Only index-side display metadata or upstream attribution fields for an already
  published immutable version are supplemented through `metadata-overrides.toml`.
- Only the external catalog description for the same full version changes. Increment `taffish:revision`; never replace the prior revision or change the published tag.

Increment `release` when:

- The Dockerfile changes.
- `src/main.taf` changes.
- `taffish.toml` fields that affect installation, runtime, containers, or smoke
  change.
- Shipped README, help or interface files change. Update the interface version; start the first official description of the new full version at revision 1.
- The same upstream version needs a TAFFISH packaging fix and a new publication.

Increment the upstream version when:

- The wrapped upstream software changes, for example from `1.2.7` to `1.2.8`.

Do not overwrite published tags. The public index trust model depends on stable
release refs, source commits, container digests, and smoke/trust records.

## Pre-Publish Checks

**Review the delivery tree.** For an existing repository, run these commands at the App root:

```sh
git rev-parse --show-toplevel
git status --short --untracked-files=all
git ls-files -- target/ release.md
git diff --check
git diff --cached --check
```

The Git root must be the App directory, not a parent repository. For a new project outside Git, verify the target and authorization to create a repository separately. Review everything a `git add -A` would include, untracked files and ignore rules. The root `.gitignore` must ignore `release.md` and list `/target/*` followed by `!/target/.gitkeep`. Ignore rules do not untrack files. Check that `LICENSE` contains real text and that `docs/interface.cwl` and `target/.gitkeep` will be regular files in the proposed commit.

**Verify the actual build.** These examples use a thin tool. Substitute a versioned command and real small inputs for a flow. Review any dependency changes made by the build.

```sh
taf check
taf build
taf check
cmp docs/interface.cwl target/.taf-my-tool-v1.0.0-r1/docs/interface.cwl
target/taf-my-tool-v1.0.0-r1 --version
target/taf-my-tool-v1.0.0-r1 --help
target/taf-my-tool-v1.0.0-r1 --compile --help
```

**Test each backend.** This Docker example forwards `--help`. If you [reuse an existing image](container-apps.en.md#local-testing) without declaring a Dockerfile, skip the first two lines and still test both the working project and the built launcher:

```sh
docker build --check -f docker/Dockerfile .
taf build --image --backend docker
taf run --backend docker -- --help
TAFFISH_CONTAINER_BACKEND=docker target/taf-my-tool-v1.0.0-r1 -- --help
```

Check every declared platform. Run `[smoke]` commands in fresh offline environments and verify exit codes. Separately test small inputs, outputs, failures and writes to mounted paths through the real wrapper. Test Podman and Apptainer separately; Docker results cannot establish their behavior.

For tools that use pipes, capture stdout and stderr separately and check output bytes and exit status. Scripts generated by 0.13.2 send automatic pull progress to stderr. A [failed pull](troubleshooting.en.md#ghcr-image-pull-fails) should stop the script before the container starts.

**Preview the intended channel.** For a recommended release:

```sh
taf publish --release --dry-run
```

Add `--pre` for a prerelease or `--no-latest` for a maintenance release. Use `taf publish --dry-run` for a tag-only publish. The preview may contact the remote but does not build, commit or push. Expect `outcome: planned` and `remote: checked`, with no skipped or unavailable required checks. Only for a verified missing first repository, preview with `--create-repo` and accept `remote: missing`, leaving creation to the maintainer. A successful preview is not publication.

A preview does not reserve the repository and tag. On a failed preflight or same-tag conflict, follow [publish recovery](troubleshooting.en.md#publish-retry) to check for an existing transaction. Do not add `--create-repo` to one already in progress.

Checklist:

- `taffish.toml` has no `TODO`.
- `[upstream]` records the upstream license and, for scholarly bioinformatics
  tools, verified `citation`, `doi`, and optionally `pmid`.
- `docs/help.md` exists and matches command, image, and version.
- For TAFFISH 0.13.0 or later, the release commit includes a valid, `ready` `docs/interface.cwl` for this App and full packaging version. [App publishing guide](app-developer-guide.en.md#publish)
- `README.md` matches command, image, and version.
- For a GitHub Release, `release.md` starts with a concise, accurate summary, not a placeholder.
- `src/main.taf` image tag matches `[container].image`.
- The image built by Dockerfile contains all commands declared in smoke.
- The preview reports the intended repository, tag, channel, build option and commit message.

## Post-Publish Checks

After publishing:

1. For images, verify a successful workflow, GHCR visibility and matching platform digests for the published commit.
2. Wait for `taffish-index` to update. Inspect `index/reports/latest.json`, `index/index.json`, `index/packages/<name>.json` and `index/commands/<command>.json`.
3. Check the source commit, interface source and revision, image, smoke and trust status for the full version. Do not assume it is the default.

```sh
taf update
taf info my-tool 1.0.0-r1
taf install --dry-run my-tool 1.0.0-r1
```

If this release is now recommended, try [`taf search gc-content --compact --json`](index-json-spec.en.md#compact-query) to check whether the example keyword finds the package. Search checks package fields and the recommended release only. Look up other releases by full ID.

After previewing, install in an isolated environment when authorized and invoke `taf-my-tool-v1.0.0-r1`. The index selects a bundled or independent catalog description. See [App interfaces](app-interfaces.en.md).

If indexing fails, first decide whether the cause is:

- App metadata or smoke.
- Image build failure or GHCR visibility.
- Index builder, TOML parser, or trust gate bug.

Do not rush into a new app release before identifying the root cause. Fix index
bugs in the index; fix app bugs in the app.

## Things Not To Do

Do not:

- Add unsupported fields to `taffish.toml`.
- Use `latest` as a formal image tag.
- Overwrite published tags.
- Bump an app release because of an index bug.
- Edit `target/` artifacts by hand.
- Remove user-facing functionality only to pass smoke.
- Write a Dockerfile that only satisfies smoke but cannot support real user
  workflows.
- Make smoke depend on network access, remote databases, credentials, or large
  test data.
- Copy large upstream manual sections into `docs/help.md`.
- Maintain long bilingual content in every app README.

## Augustus Template Notes

Early `augustus` packaging illustrates these principles:

- `taffish.toml` stays close to the `taf new` structure and uses only supported
  fields.
- `src/main.taf` is a thin wrapper that delegates to upstream `augustus`.
- Dockerfile keeps user-relevant `augustus-data` and `augustus-doc`.
- Smoke first checks a functional entry point, then checks the exact version.
- `docs/help.md` explains default calls, `--`, command mode, and container
  metadata.
- `README.md` explains installation, usage, package metadata, container
  contents, upstream source, and maintainer checks.
- `release.md` first line can be used as the publish message, and the full file
  can be used as GitHub Release notes.

Do not copy an old project as a new scaffold. Use the matching `taf new` and supply the English interface description, current workflow and verification evidence.
