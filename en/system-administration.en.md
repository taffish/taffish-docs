# TAFFISH System Administration

[English](system-administration.en.md) | [中文](../zh/system-administration.cn.md)

**For TAFFISH 0.13.2.** Check the version with `taf --version`. Older guides are available for [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/system-administration.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/system-administration.en.md) and [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0).

This guide is for administrators who install TAFFISH on shared workstations,
servers, or HPC login nodes. It covers system scope, permissions, shared shell
integration, container backends, and the boundary between centrally managed
apps and per-user state.

TAFFISH is not a scheduler. A system-installed `taf-*` command can be called
from ordinary shell, Slurm/PBS/LSF scripts, workflow systems, Python, R, or AI
clients, while the surrounding platform remains responsible for job
scheduling and resource policy.

## Table Of Contents

- [Scope Model](#scope-model)
- [Default Layout](#default-layout)
- [Install TAFFISH System-Wide](#install-taffish-system-wide)
  - [Local installation and runtime terms](#local-installation-and-runtime-terms)
- [Initialize A Managed Installation](#initialize-a-managed-installation)
- [Scope-Aware Command Matrix](#scope-aware-command-matrix)
- [Configuration And Mirrors](#configuration-and-mirrors)
- [Mixed System And User Deployments](#mixed-system-and-user-deployments)
- [Command Paths](#command-paths)
- [System-Wide Shell Completion](#system-wide-shell-completion)
- [System-Wide Vim And Neovim](#system-wide-vim-and-neovim)
- [Container Backend Policy](#container-backend-policy)
- [Apptainer On Shared Systems](#apptainer-on-shared-systems)
- [Upgrade TAFFISH And Apps](#upgrade-taffish-and-apps)
- [Backup And Removal](#backup-and-removal)
- [Operational Checklist](#operational-checklist)

## Scope Model

TAFFISH supports two independent state scopes:

| Scope | Purpose | Default home |
| --- | --- | --- |
| `--user` / `-u` | State and apps owned by one user | `~/.local/share/taffish` |
| `--system` / `-s` | Shared state and apps managed for the machine | `/opt/taffish` |

Installing the `taf` binary system-wide does not change the default scope of
later commands. Scope-aware commands still default to user scope on every
invocation. Without `--system`, `taf update` updates the calling account's user
index, not the shared index. When run as root, that is root's user index.

Use explicit scope in scripts, runbooks, and administrator examples.

## Default Layout

| Item | User scope | System scope |
| --- | --- | --- |
| Core commands | `~/.local/bin` | `/usr/local/bin` |
| Installed app commands | `~/.local/share/taffish/bin` | `/usr/local/bin` |
| TAFFISH home | `~/.local/share/taffish` | `/opt/taffish` |
| Config | `~/.local/share/taffish/config.toml` | `/opt/taffish/config.toml` |
| Cached index | `<home>/index/current.json` | `<home>/index/current.json` |
| Installed app source/metadata | `<home>/apps` | `<home>/apps` |
| Apptainer SIF cache | `<home>/images/sif` | `<home>/images/sif` |

Custom deployments can set `TAFFISH_SYSTEM_HOME` and `TAFFISH_SYSTEM_BIN_DIR`. Administrators and users should keep the same values. Check the shared configuration path with `taf config path --system` and the launcher path with `taf which --system APP` after installation.

## Install TAFFISH System-Wide

Choose GitHub or Gitee in [Quick Start](quick-start.en.md#install). Download just the installer from the `v0.13.2` tag, verify its origin independently and save it as `install-taffish.sh` for the commands below. If you have a package, see [local installation](#local-installation-and-runtime-terms). Before upgrading, review [migration checks](quick-start.en.md#migration).

Preview in an administrator-controlled directory. A dry run neither downloads nor writes files and does not prove that signatures verify.

```sh
sh install-taffish.sh --system --version 0.13.2 --verify gpg --dry-run
```

After checking scope, paths and links, an administrator can run `sudo sh install-taffish.sh --system --version 0.13.2 --verify gpg`. On Linux, read the terms below first. With `--prefix DIR`, commands go to `DIR/bin` and data to `DIR/share/taffish`. Set both system variables above for later calls. For non-ASCII paths, use a UTF-8 locale and check `taf config path --system`.

For 0.11.0, if Gitee returns HTTP 403 for a macOS Apple Silicon binary, use the
[instructions for installing from the tagged archive](quick-start.en.md#other-installation-options).
For a shared installation, run the installer as root with `--system` instead of `--user`; keep `--verify gpg`.

The default system install writes the three core commands to `/usr/local/bin`, creates the shared data directory and copies completion and Vim files. It leaves global and personal shell startup files unchanged. Check command paths both on the login node and in the actual job environment.

The GitHub installer uses built-in or existing settings by default. Gitee creates a `china` profile only if the file is missing. Upgrading or changing the download site preserves existing settings by default. Check them with `taf config --system` and `taf config path --system` in the original scope and data directory.

**Automation should check both the exit status and the [post-install summary](troubleshooting.en.md#post-install).** Stop deployment on a nonzero exit. Even with exit status 0, directory setup, configuration checks or an index refresh can report a `warning`. If only `update=warning` appears, retry `sudo taf update --system` once online. Expect `update=skipped` with `--local` or `--no-update`. Add `--verbose` during installation for more detail.

Standard paths create shared links to the [bundled Skill](agent-skill.en.md) without touching user directories or MCP configuration. Custom paths default to installing the managed copy without new links. `--skill-links none` skips new links this time. `--no-skill` remembers the choice to skip installation or updates. Both keep existing links. Apply the same policy to preview and installation.

<a id="local-0120-candidate-and-runtime-terms"></a>

### Local installation and runtime terms

Prepare the matching 0.13.2 installer, complete platform package and verification
files as described in [Quick Start](quick-start.en.md#local-and-offline-installation).
Neither official platform package requires a separate Lisp installation.
[x86-64 Linux](troubleshooting.en.md#linux-runtime) requires glibc 2.17+, suitable kernel features, `tar` and `gzip`; Apple Silicon needs macOS 15 or later and uses
the system `tar`. When upgrading macOS from 0.11.0, keep its Homebrew `zstd`
until the old commands have been replaced.

With `gpg` and `gpgv` available, read the runtime terms from the verified
package first. This command does not install or execute its programs:

```sh
sh install-taffish.sh --local --version 0.13.2 --verify gpg --show-runtime-license
```

Linux users do not need to buy or install LispWorks. For a shared installation, arrange for users to read and accept the terms. Accept on their behalf only if authorized. **Read the Agreement ID in the output above.** Packages with the same TAFFISH version can carry different terms.

| Terms in the Linux package | Installation, reinstallation and upgrades |
| --- | --- |
| `TAFFISH-LW-RUNTIME-2` (0.13.0, 0.13.1 and 0.13.2) | The installer displays a notice and continues without reading from a terminal. Installing or using TAFFISH means you accept the terms. If you disagree, do not install or use it. Existing scripts can keep `--accept-runtime-license`. |
| `TAFFISH-LW-RUNTIME-1` (including 0.12.0) or unrecognized terms | Type `yes` on the controlling terminal. Without one, installation stops unless you pass `--accept-runtime-license`. Use that flag only after reading the terms and confirming you can accept them. |

After confirming revision 2 and agreeing to its terms, an administrator can install offline with the same files.

```sh
sudo sh install-taffish.sh --local --version 0.13.2 --system --verify gpg
```

Both platforms install the license files under `<TAFFISH_HOME>/share/licenses/`. The Linux receipt records the terms file, its hash and `runtime_license_acceptance`. The value is `installation` for acceptance by installation, `flag` for the explicit option or `terminal` for a typed `yes`. On macOS you can read the SBCL notices without a Linux license prompt.

New shared directories normally use `0755`. Existing permissions are preserved. Even after successful installation, check as an ordinary user that all parent directories are accessible, all three commands work, and shared Apps and required links are readable.

`--local` skips the online index update. When network access is appropriate,
refresh the shared index explicitly with `sudo taf update --system`.

## Initialize A Managed Installation

For a manual or incomplete deployment, inspect the shared layout and locate the configuration first.

```sh
taf doctor --system
taf config path --system
```

Use `sudo taf doctor --init --system` only to create missing directories. If there is no configuration file and you need an explicit profile, choose either `sudo taf config init --system --github` or `sudo taf config init --system --china`. Skip initialization for an existing file. Once online, refresh with `sudo taf update --system` and run `taf doctor --system` as a regular user.

Use `--force` below only to replace existing shared settings with the China mirror profile. Check and back up the file at the path shown above first.

```sh
sudo taf config init --system --china --force
sudo taf update --system
```

Install and check a shared App in the default locations. Skip the install line if the system already has this release. `--system` selects the scope to inspect. The shell still follows its own search path. If a personal copy exists too, check the launcher reported by `taf which` and use absolute paths for the shared launcher and compiler. Adjust these paths for custom installations. Run the last line as a regular user with access to the container backend. For Apptainer, have that user run `taf doctor --init --user` first to prepare a personal cache.

```sh
taf search --system fastqc
sudo taf install --system fastqc 0.12.1-r1
taf list --system
taf which --system fastqc 0.12.1-r1
TAFFISH=/usr/local/bin/taffish /usr/local/bin/taf-fastqc-v0.12.1-r1 -- --version
```

## Scope-Aware Command Matrix

| Command | Typical system use | Writes system state |
| --- | --- | --- |
| `taf update` | `sudo taf update --system` | yes |
| `taf search` | `taf search --system <QUERY>` | no |
| `taf info` | `taf info --system <APP>` | no |
| `taf install` | `sudo taf install --system <APP>` | yes unless dry-run |
| `taf outdated` | `taf outdated --system` | no |
| `taf upgrade` | `sudo taf upgrade --system --yes` | only when applied |
| `taf upgrade --interfaces` | `taf upgrade --interfaces --all-installed --system` | read-only preview; writes only with `--yes` |
| `taf prune` | `sudo taf prune --system --yes` | only when applied |
| `taf uninstall` | `sudo taf uninstall --system <APP>` | yes unless dry-run |
| `taf list` | `taf list --system` | no |
| `taf which` | `taf which --system <COMMAND>` | no |
| `taf doctor` | `taf doctor --system` | only with `--init` |
| `taf config` | `taf config --system` | with `init` or `language <LANGUAGE>`; display commands are read-only |

Project-local commands such as `taf new`, `taf check`, `taf run`, `taf build`,
and `taf publish` are not system package-management commands.

## Configuration And Mirrors

User scope loads configuration in this order:

1. system config;
2. user config;
3. explicit `TAFFISH_CONFIG` file.

Later files override earlier files. This lets an administrator publish a site
default while allowing a user override when local policy permits it. System
scope reads the system config and an optional explicit config, but not the user
config.

Inspect both views when diagnosing a shared machine:

```sh
taf config --system
taf config path --system
taf config --user
taf config path --user
```

`taf config language --system` displays the language settings. To save a system
language, use `sudo taf config language en --system` (or `zh`); this requires root.

The source rewrite mechanism changes app repository clone URLs. It does not
rewrite container registry URLs. A private or regional deployment must ensure
that the selected container images are reachable separately.

## Mixed System And User Deployments

A common deployment installs only the three core commands system-wide, while
each researcher keeps personal apps and indexes in user scope:

```sh
export PATH="$HOME/.local/share/taffish/bin:/usr/local/bin:$PATH"
command -v taf
command -v taffish
command -v taffish-mcp
```

All three core commands should resolve to `/usr/local/bin`. Check them before initializing user state. Do not put an older core in `~/.local/bin` ahead of the shared commands.

```sh
taf doctor --init --user
taf update --user
taf install --user fastqc
```

Users may also run centrally installed commands from `/usr/local/bin`. To
inspect central install metadata, they must use `taf list --system` or
`taf which --system`; default `taf list` reads their user home.

## Command Paths

System App launchers and the three core commands share `/usr/local/bin` by default. Verify that this directory is in each user's `PATH`.

For user installs, core and app commands are intentionally separated:

```text
~/.local/bin                    # taf, taffish, taffish-mcp
~/.local/share/taffish/bin     # installed taf-* commands
```

`taf doctor --user` and `taf doctor --system` check whether the App command directory for the selected scope is in `PATH`. If multiple installations coexist, invoke the intended binary by its full path, for example `/usr/local/bin/taf doctor --system --json`, and check for a [`core_command_path` warning](troubleshooting.en.md#path).

## System-Wide Shell Completion

Installed completion files are under `/opt/taffish/share/completions`.

For Bash with `bash-completion`:

```sh
sudo install -m 0644 /opt/taffish/share/completions/bash/taf /etc/bash_completion.d/taf
sudo install -m 0644 /opt/taffish/share/completions/bash/taffish /etc/bash_completion.d/taffish
```

Alternatively, source both files from the global interactive Bash startup
file:

```sh
source /opt/taffish/share/completions/bash/taf
source /opt/taffish/share/completions/bash/taffish
```

Debian-family systems commonly use `/etc/bash.bashrc`; Red Hat-family systems
commonly use `/etc/bashrc`.

For Zsh, add the installed directory to global `fpath` before `compinit`:

```zsh
fpath=(/opt/taffish/share/completions/zsh $fpath)
autoload -Uz compinit
compinit
```

For Fish, copy the two `.fish` files into a vendor completion directory such
as `/usr/share/fish/vendor_completions.d` or
`/usr/local/share/fish/vendor_completions.d`. Shell package layouts vary, so
inspect the target system before choosing a global path.

## System-Wide Vim And Neovim

Installed Vim files are under `/opt/taffish/share/vim`. Add that directory to a
global Vim configuration:

```vim
set runtimepath+=/opt/taffish/share/vim
```

Alternatively, copy `syntax/taf.vim` and `ftdetect/taf.vim` into the site's Vim
runtime. Common locations include `/usr/share/vim/vimfiles`,
`/usr/local/share/vim/vimfiles`, and `/etc/xdg/nvim`, but the correct path is
operating-system specific.

## Container Backend Policy

TAFFISH selects an available backend or accepts an explicit backend override.
A site should document which backend is supported:

- Docker uses a daemon and site-level socket permissions. Membership in the
  Docker group is security-sensitive.
- Podman is often per-user and rootless; image stores may not be shared between
  users.
- Apptainer is usually the best fit for HPC and shared Linux systems without a
  user-accessible Docker daemon.

Machine-specific runtime arguments belong in environment variables such as
`TAFFISH_DOCKER_RUN_ARGS`, `TAFFISH_PODMAN_RUN_ARGS`, and
`TAFFISH_APPTAINER_RUN_ARGS`. Scheduler directives and resource requests stay
in the surrounding job script or workflow system.

## Apptainer On Shared Systems

Sharing a launcher does not share the image. By default, TAFFISH checks the system cache before the personal cache. Only if neither has a matching SIF filename does it look for a place to write in the same order. The ordinary CLI also [mounts the caller’s home and current working directories](security-model.en.md#container-runtime-boundaries). Do not run apps with `sudo` to populate the cache. Even `-- --help` executes code from the image.

**Per-user cache.** Keep the system cache writable only by administrators. Each user runs `taf doctor --init --user` to create any missing personal directories. Images missing from the system cache can then be pulled into the personal cache on first use.

**Administrator-managed cache.** For the shared FastQC installation above, print the generated script as a regular user:

```sh
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH=/usr/local/bin/taffish /usr/local/bin/taf-fastqc-v0.12.1-r1 --compile --version
```

Check the image source and expected filename in `taffish_pull_ref` and `taffish_sif_name`. Run `apptainer pull` separately as a regular user in a private directory and verify the image according to site policy. An administrator can then place the verified file under its expected name in `${TAFFISH_SYSTEM_HOME:-/opt/taffish}/images/sif` for read-only use. Do not run the generated script as an administrator.

**Shared writable cache.** The system installer creates a missing SIF directory with mode `0755` and preserves existing permissions by default. Consider `--shared-sif-cache` only if you trust everyone who can write to the cache. It sets mode `1777` on the SIF directory only. The sticky bit cannot prevent someone else from creating a matching image file first. `taf doctor --system` reports the cache policy without changing permissions.

## Upgrade TAFFISH And Apps

**Core and Skill.** Follow [the migration checks](quick-start.en.md#migration) to coordinate a pause in history writes and inspect user launchers and receipts. Use the site-approved installer with `--system`, the original paths and the same Skill policy. Recheck paths and actual use as an ordinary user. Reconnect MCP clients and verify each identity and mode.

**Shared Apps.** Refresh the same scope, then preview software and [parameter help](app-interfaces.en.md) separately:

```sh
sudo taf update --system
taf outdated --system --json
taf upgrade --system
taf upgrade --interfaces --all-installed --system
```

After review, use `sudo taf upgrade --system --yes` for software or `sudo taf upgrade --interfaces --all-installed --system --yes` for descriptions alone. For a single release, replace `--all-installed` with [`APP SELECTOR`](quick-start.en.md#pin).

**Review removal separately.** Preview again with `taf prune --system` after an upgrade. Check for old versions pinned by Flows or jobs; pruning does not check these dependencies. Use `sudo taf prune --system --yes` only after confirming removal is safe.

`upgrade --prune-old`, `prune`, and `uninstall` remove TAFFISH app source,
metadata, and launchers. They do not remove Docker, Podman, Apptainer, or SIF
image caches.

## Backup And Removal

Back up a customized `/opt/taffish/config.toml` and any locally managed app or
index data before changing the system home. TAFFISH currently has no dedicated
core uninstaller.

Before removing the core:

1. List and uninstall centrally managed apps with `--system` as appropriate.
2. Preserve configuration, logs, or caches required by local policy. Use `readlink` to identify and detach only Skill links pointing to this installation.
3. Remove `/usr/local/bin/taf`, `/usr/local/bin/taffish`, and
   `/usr/local/bin/taffish-mcp`.
4. Remove `/opt/taffish` only after confirming that no retained state remains.

Do not remove `/usr/local/bin/taf-*` by a broad wildcard on a machine that may
contain unrelated commands. Use `taf list --system`, `taf which --system`, and
the recorded install metadata to identify TAFFISH-managed launchers.

## Operational Checklist

- [ ] Ordinary users can run all three core commands. Paths, versions and receipts match, and required Skill links are readable.
- [ ] `taf doctor --system` reports the intended home and command bin.
- [ ] `taf config --system` shows the intended index and mirror policy.
- [ ] `taf search --system <QUERY>` reads the system index.
- [ ] A test app can be installed with `sudo taf install --system APP`.
- [ ] The app command is visible in ordinary user `PATH`.
- [ ] The selected container backend works for ordinary users.
- [ ] Apptainer cache ownership follows an explicit site policy.
- [ ] Bash/Zsh/Fish completion is enabled only in the shells the site supports.
- [ ] Vim/Neovim integration is installed only where site policy expects it.
- [ ] Core and app upgrade responsibilities are documented separately.
- [ ] Backup and removal paths are documented for the local machine.

For user workflows, continue with the [TAFFISH Quick Start](quick-start.en.md).
For runtime failures, use [TAFFISH Troubleshooting](troubleshooting.en.md).
