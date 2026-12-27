# TAFFISH Quick Start

[English](quick-start.en.md) | [中文](../zh/quick-start.cn.md)

**TAFFISH 0.13.2** · [Upgrade or roll back](#migration) · [Offline install](#local-and-offline-installation) · [Shared servers](system-administration.en.md) · [Contents](#table-of-contents) · Older guides [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/quick-start.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/quick-start.en.md) / [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0)

[Install TAFFISH](#install) for your account and [run FastQC](#first-run) to check that your container starts. You need no input files or script. If you're already set up, [search by task](#find) or [pin a release for a script](#pin).

## What You Install

Use `taf` to find and install Apps, `taffish` to compile `.taf` scripts to shell, and `taffish-mcp` to connect AI clients. Installing these three commands requires no container.

<a id="install"></a>

## Install TAFFISH

Use Bash or Zsh with `curl`. Supported platforms are Apple Silicon Macs running macOS 15 or later and x86-64 Linux with glibc 2.17 or later, `tar`, `gzip` and the [required kernel features](troubleshooting.en.md#linux-runtime).

**On Linux, read the [bundled runtime terms](https://github.com/taffish/taffish/blob/v0.13.2/licenses/LISPWORKS-RUNTIME.txt) first.** Under revision 2, installing or using TAFFISH means you accept the terms. The installer displays a notice and continues without prompting. If you disagree, do not install or use TAFFISH.

**Choose an installation scope.** If you have an existing installation, read the [upgrade steps](#migration) first.

- **Personal install (recommended)** covers your account only and requires no administrator privileges. Run one of the two lines below. Both fetch the script from the `v0.13.2` tag and install the [matching platform package](https://github.com/taffish/taffish/releases/tag/v0.13.2) only after the script downloads successfully. First confirm that the selected provider has both the tag and your platform package.
- **System-wide install** makes TAFFISH available to everyone on the machine and requires administrator privileges. To install 0.13.2 specifically, follow the [system administrator guide](system-administration.en.md#install-taffish-system-wide). To use the installer from `main`, choose a [system-wide command in the Core repository](https://github.com/taffish/taffish/blob/main/README.md#standard-install).

Even when the core is installed system-wide, `taf` manages your personal Apps by default. Specify `--system` to manage shared Apps. See the [scope examples](#choose-user-or-system-scope).

A standard personal install sets up `PATH` as needed in interactive Bash or Zsh and links the [bundled Skill](agent-skill.en.md) by default. To skip either step, add `--no-modify-path` or `--no-skill` before the final `)`. The installer remembers these choices. Add `--dry-run` to preview the plan after downloading the script.

<a id="github"></a>

**GitHub**

```sh
(f=$(mktemp) && trap 'rm -f "$f"' EXIT && curl -fsSL -o "$f" https://raw.githubusercontent.com/taffish/taffish/v0.13.2/install/install-taffish.sh && sh "$f" --user --version 0.13.2)
```

<a id="gitee"></a>

**Gitee** is an alternative when GitHub is slow. It uses the China mirror for a new configuration and keeps existing settings by default.

```sh
(f=$(mktemp) && trap 'rm -f "$f"' EXIT && curl -fsSL -o "$f" https://gitee.com/taffish-org/taffish/raw/v0.13.2/install/install-taffish.gitee.sh && sh "$f" --user --version 0.13.2)
```

The default `auto` mode checks both archive and program hashes. To require both signatures, install `gpg` and `gpgv` and add `--verify gpg`. Package signatures do not authenticate the script. For stricter deployments, [verify the script independently](security-model.en.md#installer-and-mirror-behavior).

<a id="path"></a>

### Set your command path

**Open a new terminal** and check the command path and version.

```sh
command -v taf
taf --version
```

A **personal install** should select `$HOME/.local/bin/taf` by default and report `0.13.2`. If you used the default paths and want to keep using the original terminal, run this line and check again.

```sh
export PATH="$HOME/.local/bin:$HOME/.local/share/taffish/bin:$PATH"
```

A **system-wide install** should select `/usr/local/bin/taf` by default. To try FastQC in your account, [add your personal App directory to PATH](system-administration.en.md#mixed-system-and-user-deployments) first. For a custom install, or if you skipped automatic setup, [set the paths manually](troubleshooting.en.md#path) as the installer suggests.

If the only warning is `update=warning`, the core is installed. Check the network. For a personal install, retry `taf update --user` below. For a system-wide install, an administrator retries `sudo taf update --system`. See [post-install warnings](troubleshooting.en.md#post-install) for other cases.

<a id="first-run"></a>

### Run FastQC for the first time

Have Git, network access and a working Docker, Podman or Apptainer backend ready. Run one line at a time as a regular user from a project directory. Stop if a step fails. The last line starts a container and may download its image on first use. By default, it also [mounts your home directory](security-model.en.md#container-runtime-boundaries).

This example installs FastQC for your account. The first line creates missing personal directories, including the Apptainer cache. The second refreshes your personal index. Skip the corresponding line only if a personal install reported `doctor=ok` or `update=ok`. If `taf list --user` already shows this release, skip the install line.

```sh
taf doctor --init --user
taf update --user
taf install --user fastqc 0.12.1-r1
taf-fastqc-v0.12.1-r1 -- --version
```

Expect `FastQC v0.12.1`. Here `0.12.1` identifies the upstream version and `r1` the packaging revision. The first `--` passes `--version` to the tool in the container. For the wrapper version, run `taf-fastqc-v0.12.1-r1 --version`.

If the last step fails, check the launcher with `taf-fastqc-v0.12.1-r1 --version`. If you see the wrapper version, check the [container backend](#container-backends) and [image download](troubleshooting.en.md#ghcr-image-pull-fails). If the command is missing, start with [paths and scope](troubleshooting.en.md#path).

**Preview a command with an input file.** You can read the wrapper help and preview a run on `reads.fq.gz` even when this release has no structured parameter help.

```sh
taf-fastqc-v0.12.1-r1 --help
taf-fastqc-v0.12.1-r1 --compile fastqc reads.fq.gz
```

Check the image tag, mounts and input path in the generated script. `--compile` prints the script without pulling an image or checking the data. For a walkthrough of version-specific parameters, see the [Scanpy example](app-interfaces.en.md). In a compile preview, omit the launcher’s leading `--` but keep any separator the program itself needs. For spaces or parentheses, see [wrapper arguments](taf-script-tutorial.en.md#wrapper-calls).

## Table Of Contents

| Task | Steps |
| --- | --- |
| Get started | [Three commands](#what-you-install) · [Install](#install) · [Set paths](#path) · [Run FastQC](#first-run) |
| Try other installation options | [Run Augustus](#run-augustus-for-the-first-time) · [Other options](#other-installation-options) · [Offline install](#local-and-offline-installation) · [Choose scope](#choose-user-or-system-scope) |
| Find and use a tool | [Check the environment](#check-the-environment) · [Update the index](#update-the-hub-index) · [Search by task](#find) · [Select and install](#pin) · [Run](#run-an-installed-app) |
| Manage versions | [Upgrade or roll back the core](#migration) · [Maintain Apps](#maintain-installed-apps) · [List, locate and remove](#list-locate-and-remove-apps) |
| Configure the environment | [Containers](#container-backends) · [Configuration and mirrors](#runtime-config-and-mirrors) · [Completion and Vim](#shell-completion-and-vim-files) · [Network](#network-notes) |
| Explore further | [Find Flows](#explore-flow-routes) · [Read next](#where-to-read-next) |

## More installation and usage examples

### Run Augustus for the first time

Alternatively, install the recommended Augustus release. First compare the index recommendation with your personal installations:

```sh
taf update --user
taf search --user augustus
taf info --user augustus
taf list --user
```

If you already have the recommended release, skip both the preview and installation below. An ordinary install rejects an existing release even with `--dry-run`. If there is no recommendation, check the package’s `versions` with `taf list --online --json` and [specify a full version ID](#install-an-app).

Follow these two steps only for a recommended release you haven’t installed yet. First, preview the installation:

```sh
taf install --user --dry-run augustus
```

Review the plan before installing:

```sh
taf install --user augustus
```

If multiple versions are installed, `taf-augustus` may select another local version. Use the [versioned command](#run-an-installed-app) to pin one. From your analysis directory, inspect the generated script with `taf-augustus --compile --help`, then run:

```sh
taf-augustus -- --help
```

You should see **AUGUSTUS's own help**. The first `--` passes `--help` through
the wrapper to the tool inside the container. If the image is not cached, the
backend needs access to the container registry. See [Container Backends](#container-backends)
if the container does not start.

### Other installation options

On shared servers, follow the [administrator guide](system-administration.en.md) and use the matching installer with `--system`.

With Apptainer, a shared launcher does not mean the image is cached. A writable cache location is needed only when neither the system nor the personal cache contains a matching SIF. See [Apptainer SIF cache permissions](troubleshooting.en.md#apptainer-says-no-writable-apptainer-image-directory-found).

**For 0.11.0 only.** On Apple Silicon this release requires [Homebrew's `zstd`](troubleshooting.en.md#taffish-cannot-find-runtime-libraries-on-macos). If Gitee returns HTTP 403 for a macOS Apple Silicon binary
when you are not signed in, download the [v0.11.0 archive](https://gitee.com/taffish-org/taffish/repository/archive/v0.11.0.tar.gz)
as `taffish-v0.11.0.tar.gz` and the [matching installer](https://gitee.com/taffish-org/taffish/raw/v0.11.0/install/install-taffish.gitee.sh)
into the same directory. With GPG available, run:

```sh
sh install-taffish.gitee.sh --user --archive taffish-v0.11.0.tar.gz --verify gpg
```

Check that `"$HOME/.local/bin/taf" --version` reports `0.11.0`, then follow the [0.11.0 guide](https://github.com/taffish/taffish-docs/blob/v0.11.0/en/quick-start.en.md).

<a id="install-a-local-0120-candidate"></a>

### Local and offline installation

Both 0.13.2 packages include Han Lisp 0.5.1 and their runtime. No separate Lisp installation or compiler is required.

| Platform | Complete package | Extraction tool |
| --- | --- | --- |
| Apple Silicon, macOS 15 or later | `taffish-0.13.2-darwin-arm64.tar.xz` | System `/usr/bin/tar` |
| x86-64 Linux, glibc 2.17+ and required kernel features | `taffish-0.13.2-linux-amd64.tar.gz` | `tar` and `gzip` |

The macOS package no longer needs Homebrew or `zstd`. When upgrading from
0.11.0, keep `zstd` until the upgrade finishes. Without a receipt, the installer may run the old commands to identify them. macOS may block programs from a browser download even after verification. For offline deployment, download via `curl` on a trusted host and transfer the files.

**Download without running on a connected host.** Save the installer in an empty directory. For example:

```sh
curl -fsSL https://raw.githubusercontent.com/taffish/taffish/v0.13.2/install/install-taffish.sh -o install-taffish.sh
```

Alternatively, save the [Gitee installer for the same tag](https://gitee.com/taffish-org/taffish/raw/v0.13.2/install/install-taffish.gitee.sh) as `install-taffish.sh`. Verify the script’s origin independently: the package signature does not cover it. From the [matching package directory](https://github.com/taffish/taffish/tree/v0.13.2/target/packages-0.13.2), obtain the complete archive for the target platform, `ARCHIVE-SHA256SUMS`, `ARCHIVE-SHA256SUMS.asc` and `TAFFISH-RELEASE-KEY.asc`. Transfer these files and the installer into one directory on the target host.

**Install on the target host.** Check that `gpg` and `gpgv` are available. On Linux, first append `--show-runtime-license` to the command below to verify the files, [read the runtime terms](system-administration.en.md#local-installation-and-runtime-terms) and exit without installing. If you agree, run the original command:

```sh
sh install-taffish.sh --local --version 0.13.2 --user --verify gpg
```

`--local` uses the local archive and skips the post-install index update. `--verify gpg` requires valid signatures for both the archive and program manifests and checks their hashes before extraction and installation respectively.

The online Gitee installer joins macOS parts in order before verifying the archive. A missing part stops installation without switching to GitHub. GitHub and Linux use whole archives. Local installation cannot read a `.parts` list directly; verify and reassemble the parts in order first. For a renamed archive, add `--archive /path/to/file` after `--local` and keep verification files beside it.

After installation, [set your command path](#set-your-command-path), [verify all three commands](troubleshooting.en.md#path) and run `taf doctor --user`. On Linux, check the [runtime requirements](troubleshooting.en.md#linux-runtime). If there is no local index, run `taf update --user` once online before searching. For offline container runs, prepare the App, dependencies and image in advance.

## Choose User Or System Scope

The rest of this Quick Start uses user scope. Scope-aware `taf` commands
default to `--user`, even if the core binary was installed system-wide.

Administrators must use `--system` consistently when managing shared state. Skip the install line if the system already has the recommended release:

```sh
sudo taf update --system
taf search --system fastqc
sudo taf install --system fastqc
taf list --system
```

Read [TAFFISH System Administration](system-administration.en.md) before
deploying shared apps, global shell/editor integration, or an HPC backend.

## Check The Environment

Run:

```sh
taf doctor --user
```

The current installer normally initializes the standard TAFFISH directories
during installation. If this is a manual or repaired install, you can initialize
missing directories with:

```sh
taf doctor --init --user
```

`taf doctor` checks paths and common executables such as `git`, `docker`,
`podman`, `apptainer`, and `taffish`. Not every optional tool is required for
every use case. For example, if you only use Docker, you do not need Podman.

`taf doctor` is read-only unless you explicitly request `--init`.
Use `taf doctor index` for a cached index or `taf doctor hub augustus` for an
installed app. To inspect the CLI language, run `taf config language`; to try
English just once, run `TAFFISH_LANGUAGE=en taf --help`. English and Chinese
are built in; the mirror choice does not choose your language.

## Update The Hub Index

The local `taf` command installs apps from a local copy of the TAFFISH Hub index.
Update it first:

```sh
taf update --user
```

This downloads the official static index by default and stores it under the selected TAFFISH home. When the index advertises a parameter catalog, the CLI also tries to verify its small manifest. It does not download all descriptions or change installed Apps. See [troubleshooting](troubleshooting.en.md#taf-update-fails) to distinguish a manifest warning from an index failure.

If the network is unstable or you want to test another index:

```sh
taf update --url INDEX_URL
```

`TAFFISH_INDEX_URL` can also override the default URL.

<a id="find"></a>

## Find Apps

If you don't know the tool's name, search by task. The first line shows up to three matches. Then try looking up tools by name.

```sh
taf search 'quality control' --compact --limit 3
taf search augustus
taf search blast
```

Starting in 0.13.1, `taf search` also checks the recommended release's summary, description, keywords and categories, among other fields. All supplied keywords must match. Add `--json` to the first line to see which metadata matched in `matched_fields`. Results depend on the local index. Check your selection before scripting it and use `taf info` to find older releases.

Show app information:

```sh
taf info augustus
taf info taf-augustus
```

List indexed apps from the local index cache:

```sh
taf list --online
```

List locally installed apps:

```sh
taf list
```

<a id="pin"></a>

## Install An App

Compare three selection rules without installing anything. Skip the last line if you already have `gget 0.30.8-r1` in your user scope:

```sh
taf info gget
taf info gget 0.30.8
taf install --dry-run gget 0.30.8-r1
```

| Input | How TAFFISH chooses a release |
| --- | --- |
| `gget` | Show the recommendation in your cached index. If there is none, inspect the available versions and choose one explicitly. |
| `gget 0.30.8` | Consider only records with that exact upstream version. Given `r1` and `r2`, this selects `0.30.8-r2` even if the recommended release is `0.30.9-r1`. |
| `gget 0.30.8-r1` | Pin the first packaging revision. To repeat an analysis, use the full ID from its record. |

`taf info` and ordinary indexed `taf install` accept an upstream version alone, including a prerelease. Spelling must match exactly. Revision numbers compare numerically (`r10` beats `r2`). A missing match is an error. Specify the full release for local lookups, repairs, removals, dependencies and MCP. See the [selection rules](index-json-spec.en.md#select-release) for examples.

**Keep the selection for your script.** In 0.13.2, the compact result includes both the selected release and an argument you can reuse.

```sh
taf info gget 0.30.8 --compact --json
```

Given the three releases above, `latest` might be `0.30.9-r1` while the selected `version_id` is `0.30.8-r2`. Record `version_id` exactly in your analysis notes. To select the same release again, pass the returned `selector`. For this example, check with `taf info gget 0.30.8-r2`. IDs beginning with a lowercase `v` or a hyphen need an extra prefix, so copy `selector` directly. Omitting `--compact` keeps the existing JSON format. [Compact query fields](index-json-spec.en.md#compact-query)

The commands below are alternatives to the install step in [Run Augustus for the first time](#run-augustus-for-the-first-time). Pick one. Skip these examples if you already have the target release. For a new installation, add `--dry-run` after `install` to preview your choice and remove it only after reviewing the plan.

Install the version recommended by the cached index:

```sh
taf install augustus
```

Install by command name:

```sh
taf install taf-augustus
```

Install an exact release using either form:

```sh
taf install augustus 3.5.0-r1
```

Or use the versioned command name:

```sh
taf install taf-augustus-v3.5.0-r1
```

If the selected version declares dependencies, `taf install` installs those
dependencies first.

Install a private or local TAFFISH app project without publishing it to the
public Hub:

```sh
taf install --from /path/to/my-private-tool
taf list
taf which taf-my-private-tool
```

`taf install --from` reads the local project's `taffish.toml`, checks the
project, copies the working tree into the selected TAFFISH home, builds the
versioned command wrapper, and records the origin as
`[local-project] <PROJECT-ROOT>`. The path may be the project root or any child
directory under it. This mode does not require `taf update` and does not
auto-install dependencies.

## Run An Installed App

TAFFISH app commands are normal shell commands. For example:

```sh
taf-augustus -- --help
taf-augustus -- --species=help
taf-augustus -- --species=human genome.fa
```

A leading `--` stops the wrapper from handling options such as `--help`. In the
three examples above, the container runs `augustus` with the options shown.
The last example assumes you have a FASTA file named `genome.fa` in your working directory.

This app also supports command mode: `taf-augustus echo 1` runs `echo 1` inside
the container. It does not run `echo` on the host or pass `echo 1` to AUGUSTUS.

Installed commands usually include:

```text
taf-<name>                  unversioned alias
taf-<name>-v<version>-r<N>   exact versioned command
```

The unversioned alias points to the newest **locally installed** version of
that command, which may differ from the index recommendation.

<a id="migration"></a>

## Upgrades and rollbacks

**Upgrading from 0.13.1?** Update `taf`, `taffish` and `taffish-mcp` together. Before using an older `taf build` on Linux, back up any Flow `taffish.toml` containing non-ASCII text. If a file was truncated, [restore a known good copy](troubleshooting.en.md#flow-manifest). Upgrading alone cannot repair it.

**Upgrading from 0.13.0?** Use the target version’s installer. The original script recognizes only the Skill in the 0.13.0 package. Standard personal installs keep existing settings and update `PATH` as needed. Use `--no-modify-path` to manage startup files yourself. [Maintain installed Apps separately](#maintain-installed-apps).

1. Before upgrading or rolling back, stop all writers to each shared history file. `taf history --path` reports only the default; check each wrapper’s `TAF_HISTORY_FILE` separately. Back up the files and check the lock paths formed by appending `.lock` (e.g. `history.jsonl.lock`). For names containing brackets or backslashes, preserve any escaped copies as well. Do not delete locks on timeout.
2. If a 0.12.0 user home’s `bin` links outside that home, create a dedicated directory inside the home outside managed data directories. Copy only the regular versioned and default launchers listed by your `<home>/apps/<package>/<version-id>/install.json` records, preserving execute bits. Repoint the link and test both names before retiring the originals.
3. Use the target version’s [installer](#install) with the original scope and paths. Preview with `--dry-run`, then omit it to apply. For offline upgrades use `--local --verify gpg`. Check all three paths, versions and [receipt hashes](troubleshooting.en.md#receipt).
4. With the 0.13.2 installer, pass `--skill-links none` each time to update the copy without creating new links. This cancels a previous opt-out. Omit all Skill options to keep a saved `--no-skill` preference. Both choices preserve existing links. Refresh the [Skill](agent-skill.en.md) and reconnect each MCP client. Check the loaded copy and mode. Omit Skill options when rolling back to a pre-0.13 installer. Existing links may still start the older server.
5. After upgrading to 0.13.2, [standard launchers normally need no rebuild](troubleshooting.en.md#old-output). Check the compiler selected by `TAFFISH` or, if unset, `command -v taffish`. **Regenerate previously exported shell scripts** from the `.taf` originals to pick up the new [image pull behavior](container-apps.en.md#image-pulls). For Flows using `taf run -b`, check the [backend selected for each step](container-apps.en.md#backend-selection).

## Maintain Installed Apps

Neither `taf update` nor `taf upgrade` upgrades the core or the Skill. After `taf update`, compare software and [parameter help](app-interfaces.en.md) separately with `taf outdated --json`. Preview help alone with `taf upgrade --interfaces APP SELECTOR` for [one exact release](#pin) or `taf upgrade --interfaces --all-installed`. Add `--yes` only after review. A working App need not have parameter help.

Install every indexed app as a preview first:

```sh
taf install --all
taf install --all --tools
taf install --all --flows
```

`taf install --all` is dry-run by default. Add `--yes` to actually install the
planned set:

```sh
taf install --all --tools --yes
```

Check whether locally installed Hub apps have newer indexed versions:

```sh
taf update
taf outdated
taf outdated --json
```

Plan or apply upgrades:

```sh
taf upgrade
taf upgrade --yes
```

`taf upgrade` is also dry-run by default. It compares local install metadata
with the current local index, so run `taf update` first. Local/private apps
installed with `taf install --from` are not silently replaced by public-index
upgrades.

Batch install and upgrade target the local index recommendation
(`latest`), not the most recently published tag, and do not automatically
downgrade. Prune requires that same-source recommendation to be installed and
verified; only reliably older versions are removal candidates. If the target
is absent or the installation evidence is inconclusive, prune protects the
affected package instead of guessing. Check pinned Flow dependencies separately before any removal, including `upgrade --prune-old`. Preview first:

```sh
taf prune
taf prune --kind flow
```

Add `--yes` only to the reviewed command.

`taf uninstall`, `taf upgrade --prune-old`, and `taf prune` remove TAFFISH app
sources, metadata, descriptions and launchers. They do not remove shared Docker, Podman, Apptainer,
or SIF image caches.

## List, Locate, And Remove Apps

List local installations:

```sh
taf list
```

Find installed files:

These commands assume you installed `3.5.0-r1`. If you installed the recommendation, substitute the actual version from `taf list`. Compare `launcher_file` with the path from `command -v`. Use `--system` for system queries.

```sh
taf which taf-augustus-v3.5.0-r1 --json
command -v taf-augustus-v3.5.0-r1
```

Preview removal of one version:

```sh
taf uninstall taf-augustus-v3.5.0-r1 --dry-run
```

If multiple versions match, you must supply a full ID or exact command. Omit `--dry-run` only after reviewing the target.

## Container Backends

Most bioinformatics tool apps run inside containers. TAFFISH can use Docker,
Podman, or Apptainer depending on the app and local environment.

Common checks:

```sh
docker run --rm hello-world
podman run --rm hello-world
apptainer --version
```

You only need the backend you plan to use. On HPC or shared Linux servers,
Apptainer is often the most practical backend. On laptops, Docker or Podman are
often simpler.

For system-wide installs with Apptainer, app commands and SIF image caches have
different permission requirements. If normal users see
`no writable apptainer image directory found`, use the
[Apptainer SIF cache FAQ](troubleshooting.en.md#apptainer-says-no-writable-apptainer-image-directory-found).

For installed `taf-*` commands or direct `taffish` compilation, set
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` to force generic
`<container:...>` tags at runtime:

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-augustus-v3.5.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-augustus-v3.5.0-r1 --compile --help
```

This does not override explicit `<docker:...>`, `<podman:...>`, or
`<apptainer:...>` tags. In local project runs, `taf run --backend ...` has
priority over the environment variable. Starting in 0.13.2, the explicit choice propagates through automatically compiled inline calls, even when the parent has no container. To override it for a step, name the specific backend in that step’s tag.

TAFFISH `0.9.0` also supports backend-specific container runtime arguments. Use
structured `.taf` tag arguments for app requirements, such as an app that needs
GPU access:

```taf
<container:ghcr.io/taffish/my-gpu-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
  my-gpu-tool --help
```

Use runtime environment variables for machine, site, or one-off differences
that are not part of the app implementation:

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_APPTAINER_RUN_ARGS="--bind /scratch:/scratch" taf-my-tool ...
```

In short: put app-specific runtime needs in `.taf`; put local execution policy
in environment variables.

If a container backend reports errors before the app starts, first check the
backend itself. For example:

```sh
podman system df
podman ps -a
podman machine list
```

If Podman reports `crun: create keyring ... Disk quota exceeded`, see
[Podman Machine Or crun Errors](troubleshooting.en.md#podman-machine-or-crun-errors).
It may be a Linux keyring quota limit rather than filesystem disk space.

By default, the ordinary CLI mounts your home and current working directories at the same paths in the container. Run apps from project, data or scratch directories. Running from `/usr/bin` or `/usr/local/bin` can hide tools in the image. Changing directories does not remove the home mount. See [container runtime boundaries](security-model.en.md#container-runtime-boundaries).

TAFFISH still uses container images from the locations declared by app packages,
often GHCR. Mirror configuration currently covers index download and app
repository cloning; container image access must still be available from the
machine that runs apps.

## Runtime Config And Mirrors

`taf` includes a small runtime config file for stable mirror and custom source
support.

Default config paths:

```text
user   = ~/.local/share/taffish/config.toml
system = /opt/taffish/config.toml
```

Inspect the effective config:

```sh
taf config --user
taf config path --user
```

The GitHub installer skips configuration initialization by default. The Gitee installer creates a `china` profile if the file is missing. Switching download sites keeps your existing configuration. If the index URL differs from what you expect, check `TAFFISH_INDEX_URL`. Run the next command only if the path shown above has no file and you want an explicit GitHub profile.

```sh
taf config init --user --github
```

For a new China mirror profile, use `--china` in place of `--github`. If the file exists, inspect and back it up. Use `--force` below only to replace the entire personal configuration.

```sh
taf config init --user --china --force
taf update --user
```

The China profile is a template:

```toml
schema_version = "taffish.config/v1"
profile = "china"
language = "auto"

[index]
url = "https://gitee.com/taffish-org/taffish-index/raw/main/index/index.json"

[[source.rewrite]]
from = "https://github.com/taffish/"
to = "https://gitee.com/taffish-org/"
enabled = true
```

`[index].url` controls where `taf update` downloads the static index from.
`[[source.rewrite]]` rewrites canonical app repository URLs when `taf install`
clones apps. This also makes internal mirrors possible: mirror the app
repositories and index schema, then edit `config.toml` so `from` points to the
canonical GitHub prefix and `to` points to the internal Git service prefix.

## Shell Completion And Vim Files

The installer copies shell completion files and Vim syntax files under TAFFISH
home, but it does not activate them automatically.

For a user install, completion files are usually under:

```text
~/.local/share/taffish/share/completions
```

Example Bash setup:

```sh
source ~/.local/share/taffish/share/completions/bash/taf
source ~/.local/share/taffish/share/completions/bash/taffish
```

Example Zsh setup:

```sh
fpath=(~/.local/share/taffish/share/completions/zsh $fpath)
autoload -Uz compinit
compinit
```

Example Fish setup:

```sh
mkdir -p ~/.config/fish/completions
cp ~/.local/share/taffish/share/completions/fish/taf.fish ~/.config/fish/completions/
cp ~/.local/share/taffish/share/completions/fish/taffish.fish ~/.config/fish/completions/
```

Vim syntax files are usually under:

```text
~/.local/share/taffish/share/vim
```

Copy `syntax/taf.vim` and `ftdetect/taf.vim` into the corresponding Vim or
Neovim user runtime. For system-wide activation, use the
[System Administration Guide](system-administration.en.md).

## Network Notes

If GitHub is slow or blocked in your environment:

- retry `taf update` later;
- configure your system proxy or Git proxy;
- initialize the China profile or use `taf update --url <INDEX-URL>` for a one-off index override;
- confirm that GHCR images are reachable from the machine that will run apps.

## Explore Flow Routes

Use the [TAFFISH Flow Portal](https://taffish.github.io/en/flows/) to explore analysis routes and the App versions they use. The RNA-seq example below connects the workflow steps to output files and reports.

- [RNA-seq Flow Family portal](https://taffish.github.io/rnaseq-flows/)
- [Yeast standard report](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/rnaseq_report.html)
- [Report interpretation guide](https://taffish.github.io/rnaseq-flows/examples/yeast-standard-report/04_reports/report_interpretation.html)

The RNA-seq site remains the most complete public flow-family case study. It
covers reference preparation, Salmon-based expression quantification,
differential expression, enrichment, optional alignment/count/QC evidence,
de novo mode, and final reporting. These pages demonstrate command-level
reproducibility composed from installed `taf-*` commands, not a replacement for
workflow engines.

## Where To Read Next

- [What Is TAFFISH](taffish.en.md)
- [TAFFISH System Administration](system-administration.en.md)
- [TAFFISH App Developer Guide](app-developer-guide.en.md)
- [Containerized App Best Practices](container-apps.en.md)
- [Flow And Dependencies Guide](flow-dependencies.en.md)
- [Troubleshooting](troubleshooting.en.md)
- [Build From Source](https://github.com/taffish/taffish/blob/main/docs/dev/en/build-from-source.md)
