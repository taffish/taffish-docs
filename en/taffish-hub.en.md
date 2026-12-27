# What Is TAFFISH Hub

[English](taffish-hub.en.md) | [中文](../zh/taffish-hub.cn.md)

[TAFFISH Hub](https://taffish.github.io/en/) helps you decide which tool or workflow fits a task, which release to install and what you need before running it. Look up a use, try inputs and take a draft command back to your terminal. **The site does not read your local data files, install Apps or run commands.**

## Table of contents

- [Search and choose a release](#choose) · [Find a use, option or original help](#guide) · [Draft and copy a command](#draft)
- [Keep a reproduction record](#record) · [Flow portals and example reports](#flow-portals) · [Search by task](#local-search) · [Find and install an App](#find-and-install-an-app)
- [Public resources for AI](#ai) · [From publication to inclusion](#publication) · [Mirrors and internal sources](#mirror-and-internal-source-support)

<a id="why-hub-exists"></a>
<a id="discovery-metadata"></a>
<a id="choose"></a>

## Search and choose a release

If you know the name, search for `scanpy` or `taf-scanpy` on the home page. Otherwise, [browse by task](https://taffish.github.io/en/tasks/) or search for a command or option. Check whether the match is a specific use or just a description or tag. For example, a matching file format might be an output, not an input.

Open [Scanpy 1.13.1-r1](https://taffish.github.io/en/apps/scanpy/1.13.1-r1/) and choose **Open App details**. Share the version-specific link. When switching releases, check these details again:

- **Full package version:** `1.13.1` is the software version and `-r1` is the packaging revision. The same software version can have different launchers and instructions. For a rerun, use the recorded revision, not the first item in a list.
- **Default version:** `taf install scanpy` uses the recommendation in your local index, `latest`. It can be empty and need not match the most recent release, highest version number or local alias. If there is no default, explicitly select an indexed release.
- **Source and environment:** Under **Overview**, check the package repository, pinned commit, upstream project, licenses, platform requirements and dependencies. Follow the upstream links to confirm the original software version and citation. The package license does not replace the upstream license.

<a id="upstream-source-metadata"></a>
<a id="platform-constraints"></a>
<a id="smoke-and-trust-metadata"></a>

**Checks for this version** distinguishes declared test commands from actual observations. Expand the details for the backend, required or advisory policy, platform tested and check time. A listed image architecture does not mean tests ran there. Passing a smoke check does not validate an analysis or its scientific conclusions.

<a id="guide"></a>

## Find a use, option or original help

Start with **Usage guide** to find examples, prerequisites, possible results and risks such as file writes. If you already know the command, open **Commands & parameters** and check option spelling, values, defaults and combination rules for that entry.

For example, `taf-scanpy scanpy settings` shows the current dataset directory without an analysis file. Running your own Python script uses a different entry, `taf-scanpy python`. What it reads and writes depends on the script.

The structured guide uses a verified `help-v1` description for this release, bundled with the App or supplied by the catalog. **Original help is still useful without a structured guide.** For example, [FastQC 0.12.1-r1](https://taffish.github.io/en/apps/fastqc/0.12.1-r1/) has no description in [this index snapshot](https://github.com/taffish/taffish-index/blob/c64f2014d256c5b85c9ad464350657b462a2d65d/index/packages/fastqc.json). Choose **Original help** for the [English instructions at the package commit](https://github.com/taffish/fastqc/blob/b2d0f73557f33386000c2d80428a20054192102e/docs/help.md). You can still install this version. A different release’s guide applies only to that release. A loading failure does not establish that a description is missing, and a description can be added without changing the software.

<a id="draft"></a>

## Draft and copy a command

1. In Scanpy’s **Usage guide**, find the task for running a script and choose **Build command**. In **Command builder**, start from an example or fill in your own values. Gray placeholders are not values.
2. Try `analysis.py` for the script, then add `input.h5ad` and `normalized.h5ad` as two separate script arguments, in that order. These are example names. Before running, review the script, argument order, paths visible inside the container and any risk of overwriting files.
3. **Standard** lists only the inputs for this task. **Expert** lets you add other inputs for the same command. Outside the verified scope, treat the result as a **Custom draft** or **Unconfirmed draft**. Predictions for the original task no longer apply; hard checks still do. Switching back may ask you to remove extra inputs and their quote settings.
4. Check the versioned launcher, arguments and quoting under **Terminal command**. If **Copy command** is disabled, review prompts about missing values, overlapping paths, stdin or argument binding. The result is an editable POSIX shell draft. Check any pipes, redirection and output capture separately.

**Which shell sees the quotes?** Raw text containing spaces may split into several words. Outer single or double quotes group a value in your local shell, which normally strips those quotes. If the wrapper calls another shell, use inner quotes where the release instructions require them. At the relevant layer, single quotes preserve literal text while double quotes still allow variable expansion. Hub does not expand variables or verify the arguments ultimately received.

**From draft to preview.** Locate the installed launcher with `taf which`, then [compare the same call across interfaces](taf-script-tutorial.en.md#wrapper-calls) using `--compile`. Do not paste the whole terminal command into MCP `args` or copy shell quoting into [typed inputs](taffish-mcp.en.md#app-values).

**Copyable does not mean runnable.** If the wrapper joins arguments into shell text, a title such as `A (B)` with outer quotes alone can cause a syntax error in the next shell. Use inner single quotes and check that the generated command still contains `'A (B)'`. If the first option is the program’s `--version`, use `launcher -- --version` for a direct run and `launcher --compile --version` for a preview.

Editing the terminal text creates an unchecked manual draft. The assessment below still describes the form, and further form changes will not overwrite the edit. Save any changes you need before choosing **Restore from form**.

<a id="record"></a>

## Keep a reproduction record

Under **Overview → Reproduction & sources**, download the blank JSON worksheet for this release. Keep the public evidence in `build` and `reference`. Fill in `local_only` in a copy in your project. Do not upload private paths, data or logs.

- Before running, define the comparison target, units, rules and tolerances. Record versions and digests for inputs and reference data.
- After running, add the actual software, image digest, platform, backend, arguments and defaults, random seed, threads, run log, output digests and observed differences.

A worksheet can exist without a structured guide. `state: blank` marks a template, not an installation receipt or run log. See [how to compare results](https://taffish.github.io/en/knowledge/).

<a id="dependencies"></a>

## Flow portals

Use the [Flow portal](https://taffish.github.io/en/flows/) to compare routes by research area, representative inputs and products. Open the exact Flow release to check direct dependencies and installation order. Several versions of one dependency may all be needed; they are not necessarily alternatives. Resolve uncertain dependency versions before installing.

The [RNA-seq Flow Family](https://taffish.github.io/rnaseq-flows/) explains how commands fit together. The portal itself is not an installable Flow. Explore the [yeast reference report](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/rnaseq_report.html) alongside its [interpretation guide](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/report_interpretation.html). A report may link to both the workflow that produced the results and the one that compiled the report. That does not constitute two independent checks or replace your own results.

<a id="how-users-are-served"></a>

## Find and install an App

Follow [Quick start](quick-start.en.md) to install TAFFISH and check `taf --version`.
These examples use 0.13.2 in user scope. Refreshing the index and installing from
public repositories require network access. Installation also requires Git.
You need a container backend only when you run FastQC.

<a id="local-search"></a>

### Search by task

For example, if you need quality control but have no particular tool in mind, try a local search.

```sh
taf update --user
taf search "quality control" --limit 3 --compact --json
```

`taf update` refreshes the index and tries to verify the catalog manifest, leaving installed Apps unchanged. With a cached index, the second line works offline. All terms must match, possibly in different fields. Use `summary` and `matched_fields` to check the intended data and use. Results change with the index. The first match may be unsuitable for your data.

Starting with 0.13.1, `taf search` also checks summaries, keywords and categories on the recommended release of each package. Check specific options in the [release guide](#guide) or [local parameter help](app-interfaces.en.md). On [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/taffish-hub.en.md), search by task on the website first, then look up the package or command name locally.

### Look up a known tool and release

For FastQC, run `taf update --user` first if you have no cached index. If `0.12.1-r1` is already installed in your user scope, skip the `taf install` lines in both examples and check the installed version.

```sh
taf search --user fastqc
taf info --user fastqc 0.12.1-r1
taf install --user --dry-run fastqc 0.12.1-r1
```

Even offline, `taf list --online --json` shows each cached package’s `versions` and recommended `latest_version_id`. In scripts, use [`taf info --compact --json`](index-json-spec.en.md#compact-query) to distinguish the recommendation, the selected release and the argument that selects it again.

`taf info` reads release records in the index. For this query and a regular indexed install, specifying just `0.12.1` selects the highest indexed packaging revision for that software version. To pin `-r1`, include it in both the preview and the installation. After reviewing the plan, you can install the release, check the local launcher and query the upstream version.

If you use a system-wide Core installation with Apptainer, run `taf doctor --init --user` under your own account before first use to create the personal cache directory.

```sh
taf install --user fastqc 0.12.1-r1
taf which --user fastqc 0.12.1-r1
command -v taf-fastqc-v0.12.1-r1
taf-fastqc-v0.12.1-r1 -- --version
```

The installer handles dependencies for the selected release, retrieves the source and builds a versioned launcher. The unversioned `taf-fastqc` points to the highest installed version of that command in the same scope and command directory. That may differ from the version you just installed. Compare the installation path from `taf which` with the launcher found by `command -v`. If they differ, check your `PATH` and installation scope first.

Only the last line starts FastQC and may download an image on first use. The separator `--` forwards `--version` to FastQC, which should print `FastQC v0.12.1`. Omit the separator to query the TAFFISH package version instead.

- If the site and local results differ, use `taf doctor index` for the index and `taf doctor hub` for installed Apps. Use `--system` to query shared Apps. An administrator manages the shared index and Apps. Keep `--user` when initializing your personal cache.
- To update just the parameter help for an installed version, see [App interfaces](app-interfaces.en.md). Updating help, upgrading software and repairing launchers are distinct operations.
- `taf list` shows installed versions and `taf outdated` checks for updates. `taf upgrade` and `taf prune` preview by default. Pruning considers only demonstrably older versions from the same source and requires a verified installation of the recommendation. For a private project, `taf install --from .` installs from the project directory without using the public index. Prepare its dependencies separately.

<a id="ai"></a>

## Public resources for AI

Start at [llms.txt](https://taffish.github.io/llms.txt) to find a task, option or entry. If the name is known, go straight to a public JSON directory such as [Scanpy releases](https://taffish.github.io/ai/scanpy/index.json). Select the full version, check the [site build receipt](https://taffish.github.io/build-receipt.json), source commit and description digest, and resolve relative links against the file declaring them. `guide` provides a script-free reading path, `lookup` locates entries and parameters, and `worksheet` points to a blank record. Only an explicit `status=missing` on that row establishes a missing description in this build.

Use only public terms in network queries. Back on the local machine, use the CLI or MCP to recheck scope, version, launcher and active parameter help. The site proves neither installation nor permission to execute. See the [public AI contract](https://github.com/taffish/taffish.github.io/blob/main/AI-CONTRACT.md) and [bundled Skill](agent-skill.en.md).

<a id="current-repository-layout"></a>
<a id="data-flow"></a>
<a id="automation"></a>
<a id="publication"></a>

## From publication to inclusion

<a id="app-image-builds"></a>
<a id="app-discovery-rules"></a>
<a id="taffish-index"></a>
<a id="taffishgithubio"></a>
<a id="github"></a>

1. **App repositories** publish `v<version>-r<release>` tags and build container images in their own workflows. Publication does not guarantee inclusion.
2. **[TAFFISH Index](https://github.com/taffish/taffish-index)** checks tags, `taffish.toml`, scripts, help and repository identity on a schedule or by manual request. New container releases must also pass image digest, platform and required backend smoke checks. Advisory failures are reported separately. Matching evidence can be reused. If a release is absent, check the [index report](https://github.com/taffish/taffish-index/blob/main/index/reports/latest.json).
3. **[The Hub website](https://github.com/taffish/taffish.github.io)** checks for updates on a schedule and can also receive a refresh request after the Index publishes a new commit. The site pins an index commit and its catalog snapshot, verifies the inputs, generates static pages and AI resources, then deploys through GitHub Pages. The site, public index and local cache may reflect different snapshots. `bindings_verified` confirms declared bindings, not guide coverage for every release.
4. **[The GitHub organization page](https://github.com/taffish)** links to the projects. Locally, `taf update` reads the index and `taf install` uses the cache. Neither depends on parsing the website.

<a id="index-data-model"></a>
<a id="index-metadata-overrides"></a>

The full index lives at `index/index.json` with additional `packages/` and `commands/` files. Maintainers can supplement discovery metadata and attribution or citations for existing upstream records without changing tags, source commits, images or test results. See the [Index JSON specification](index-json-spec.en.md#interface-source) for fields and description selection.

<a id="access-and-publishing-policy"></a>

## How developers publish Apps

Public browsing requires no publishing privileges. Contact the maintainers for review and repository ownership. Only authorized organization members can publish official Apps. Follow the [App developer guide](app-developer-guide.en.md#publish) to check, build and test the package, then preview the chosen channels and options. Starting with 0.13.0, `taf publish` (including `--dry-run`) requires a valid English `help-v1` description at `docs/interface.cwl` in the release commit. It must be marked `ready` and match the full package version. Prepare `release.md` first when creating a GitHub Release.

<a id="current-boundaries"></a>

## Mirror and internal source support

In `config.toml`, `[index].url` selects the index download location and `[[source.rewrite]]` changes where installation retrieves Git sources. Mirrors should preserve repositories, tags and matching commits. Check access to GHCR or other container registries separately.

Catalog retrieval follows the actual index URL. The official GitHub and Gitee indexes each use their own site for catalog files. Custom HTTP(S) URLs can supply only the index. For a local path or `file://` URL, place the matching `interface-catalog/<commit>/` tree beside the index file. See [parameter help for one release](index-json-spec.en.md#interface-source) and [system administration](system-administration.en.md).
