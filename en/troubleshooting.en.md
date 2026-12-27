# TAFFISH Troubleshooting

[English](troubleshooting.en.md) | [中文](../zh/troubleshooting.cn.md)

**For TAFFISH 0.13.2.** Check the version with `taf --version`. Older guides are available for [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/troubleshooting.en.md), [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/troubleshooting.en.md) and [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0).

Start with the step that failed. For warnings at the end of installation, read the [post-install summary](#post-install). If a command is missing, check [paths and scope](#path).

## Table Of Contents

- [Warnings after installation](#post-install)
- [`taf` Or An Installed App Command Is Not Found](#taf-or-an-installed-app-command-is-not-found)
- [Old script behavior or unexpected path expansion after upgrade](#old-output)
- [Flow `taffish.toml` changed or truncated after a build](#flow-manifest)
- [A System Install Looks Empty](#a-system-install-looks-empty)
- [Installer refuses replacement or Skill did not update](#receipt)
- [Linux reports the version but queries fail](#linux-runtime)
- [`taffish` Cannot Find Runtime Libraries On macOS](#taffish-cannot-find-runtime-libraries-on-macos)
- [`taf update` Fails](#taf-update-fails)
- [An App runs but has no parameter help](#app-help)
- [`taf install` Cannot Find An App](#taf-install-cannot-find-an-app)
- [Diagnose Or Repair An Existing Install](#diagnose-or-repair-an-existing-install)
- [GitHub Authentication Or Publish Fails](#github-authentication-or-publish-fails)
- [GHCR Image Pull Fails](#ghcr-image-pull-fails)
- [`taf run` sees no input or output is missing](#run-streams)
- [Docker Permission Denied](#docker-permission-denied)
- [Podman Machine Or crun Errors](#podman-machine-or-crun-errors)
- [Apptainer Missing `mksquashfs`](#apptainer-missing-mksquashfs)
- [Apptainer Says `no writable apptainer image directory found`](#apptainer-says-no-writable-apptainer-image-directory-found)
- [Build Backend Rejects Apptainer](#build-backend-rejects-apptainer)
- [`taf check` Rejects `[smoke]`](#taf-check-rejects-smoke)
- [Smoke Command Fails Because Of Nested Quotes](#smoke-command-fails-because-of-nested-quotes)
- [Option Is Handled By The Wrapper Instead Of The Tool](#option-is-handled-by-the-wrapper-instead-of-the-tool)
- [`exec`: Executable File Not Found](#exec-executable-file-not-found)
- [Tool Exists In The Image But Is Not Found](#tool-exists-in-the-image-but-is-not-found)
- [Container Image Exists In One Backend But Not Another](#container-image-exists-in-one-backend-but-not-another)
- [Where To Get More Context](#where-to-get-more-context)

<a id="post-install"></a>

## Warnings after installation

Check the installer's exit status first. If it is nonzero, stop at the failing step and check the [receipt and Skill](#receipt). If you see `TAFFISH 0.13.2 installed` and exit status 0, read the summary of follow-up steps. Here is an example where only the index refresh needs a retry.

```text
post-install: doctor=ok config=skipped update=warning
```

In this example the core is installed, directory initialization succeeded, configuration initialization was skipped and the index refresh failed. Once online, retry just the refresh in the original data directory and scope. Each step reports `ok`, `skipped` or `warning` independently.

| Status | What to do next |
| --- | --- |
| `update=warning` | Check the index source and network, then run `taf update --user`. For a shared install, ask an administrator to run `sudo taf update --system`. See [index updates](#taf-update-fails). |
| `update=skipped` | Both `--local` and `--no-update` skip the refresh. Update online when you need the index. |
| `config=skipped` | Existing settings may have been preserved or no initialization requested. Run `taf config --user` to see the active configuration. |
| `config=warning` | Use `taf config path --user` and `taf config --user` to locate the file and check its type, permissions and contents. Keep the original. |
| `doctor=warning` | Run `taf doctor --user` to check directories and permissions. Use `taf doctor --init --user` to create missing directories. |

For system installs, change `--user` to `--system` and use the appropriate permissions for writes. On a retry, pass `--dry-run` to preview the scope and paths or `--verbose` to see verification details and follow-up command output during installation.

<a id="path"></a>

## `taf` Or An Installed App Command Is Not Found

Open a new terminal first. A standard personal install uses `$SHELL` to add missing core and App directories. If commands are still missing and you use the default personal paths, try this line in the current terminal.

```sh
export PATH="$HOME/.local/bin:$HOME/.local/share/taffish/bin:$PATH"
```

This affects the current shell and its child processes. Before saving it for future sessions, check startup files for an existing `TAFFISH PATH` block to avoid adding it twice.

- For Zsh, check `~/.zshrc`. Set paths manually if you use a custom `ZDOTDIR`.
- For Bash, check `~/.bashrc` and the login file. The installer picks the first existing file among `~/.bash_profile`, `~/.bash_login` and `~/.profile`, in that order. If none exists, it chooses the first on macOS and the last on Linux.
- The default skips automatic setup if standard output is not a terminal or `CI` is nonempty. Follow the manual instructions for system or custom installs, unrecognized shells or symlinked startup files.
- `--no-modify-path` remembers the opt-out for the same data directory and keeps existing entries. Pass `--modify-path` to the standard personal installer to allow changes again.

Check that the three paths are the ones you intended before running the version checks.

```sh
command -v taf
command -v taffish
command -v taffish-mcp
taf --version
taffish --version
taffish-mcp --version
```

If another version still wins, invoke the **intended** `taf` by its full path. For a default personal install, run this command.

```sh
"$HOME/.local/bin/taf" doctor --user --json
```

Since 0.13.1, the `core_command_path` warning identifies core commands that conflict with the receipt. Compare `expected` and `actual` in `evidence.conflicts` and adjust the order in `PATH`. Older receipts may lack `bin_dir`, so check the paths above even if no warning appears. If an App still uses an old compiler, check the `TAFFISH` environment variable too.

If you customized `TAFFISH_USER_HOME`, also add its `bin` subdirectory. System
installs place core and app commands in `/usr/local/bin` by default; check
`taf doctor --system` when a shared command is missing.

<a id="old-output"></a>

## Old script behavior or unexpected path expansion after upgrade

[Upgrade](quick-start.en.md#migration) `taf`, `taffish` and `taffish-mcp` together and check the [actual paths](#path).

- Standard launchers select a compiler via `TAFFISH` or `PATH` at run time. Keep them if they use the new compiler. If you changed the project source or help, run `taf build` to refresh the snapshot.
- Shell scripts previously exported with `taf compile` or a launcher’s `--compile` do not update themselves. Regenerate them with the new compiler and original arguments, save separately and compare automatic mounts and pull commands before testing the results.
- 0.13.2 quotes automatic home and working-directory mounts and the container working directory. In handwritten shell, `::*WORKDIR*::` and `::*LOADDIR*::` expand to native paths. Unquoted `sample[1]` may match `sample1`. Inspect the quotes in the generated shell. Use `"$PWD"` for the shell’s current directory at run time.

<a id="flow-manifest"></a>

## Flow `taffish.toml` changed or truncated after a build

Older Linux/LispWorks builds could truncate a manifest when rewriting non-ASCII text. Back it up before rebuilding with an older version. If damaged, stop building, keep the damaged file for comparison and restore a known good copy. Check for uncommitted edits. Upgrading cannot recover lost content.

With 0.13.2, compare calls in the main file with the [declared dependencies](taffish-toml-spec.en.md#dependencies). `taf build` leaves the file untouched if commands and versions match. Otherwise it atomically replaces the manifest with a UTF-8 file and may remove stale entries and comments in the dependencies section. Inspect the diff and rerun `taf check`.

## A System Install Looks Empty

Scope-aware commands default to user scope even when `taf` itself came from a
system installation. Use system scope explicitly:

```sh
taf doctor --system
taf config --system
taf list --system
taf which --system APP_OR_COMMAND
taf search --system QUERY
```

System writes normally require administrator permission:

```sh
sudo taf update --system
sudo taf install --system APP
```

See [TAFFISH System Administration](system-administration.en.md) for the full
scope and permissions matrix.

<a id="receipt"></a>

## Installer refuses replacement or Skill did not update

If you see `refusing to replace non-TAFFISH command`, check file identity even if the versions match:

1. Compare the three paths above and the original scope. The default receipt is `~/.local/share/taffish/install-receipt.toml` or `/opt/taffish/install-receipt.toml`. Use `ls -ld` first. The commands and receipt should be regular files. Stop and investigate any symlinks.
2. Check `scope`. Use `shasum -a 256` or `sha256sum` to compare the executables with `taf_sha256`, `taffish_sha256` and `taffish_mcp_sha256`. If all three match the internal manifest of one signature-verified package but not the receipt, [pause writes first](quick-start.en.md#migration). Reinstall that matching package with `--local --verify gpg` in the original scope and paths. Recheck the receipt before upgrading. If the origin is unknown, keep the files. Do not edit the receipt or force replacement.
3. If a staged command fails its `--version` check, the installer has not replaced the original commands or receipt. If Skill setup fails, the core may already be installed. A conflict can produce a warning by default or a nonzero exit when explicitly requested. Check the [managed copy and actual links](agent-skill.en.md), refresh the client, reconnect MCP servers and verify each mode.

**Read-only check.** This example uses the default personal paths. For a system install, set `bin_dir` to `/usr/local/bin` and `receipt` to `/opt/taffish/install-receipt.toml`. For a custom install use the original paths.

```sh
bin_dir="$HOME/.local/bin"
receipt="$HOME/.local/share/taffish/install-receipt.toml"
ls -ld "$bin_dir/taf" "$bin_dir/taffish" "$bin_dir/taffish-mcp" "$receipt"
```

Continue in the same shell only if all four lines begin with `-`, indicating regular files. Match each digest to its command in the receipt.

```sh
grep -E '^(scope|version|bin_dir|taf_sha256|taffish_sha256|taffish_mcp_sha256) = ' "$receipt"
if command -v sha256sum >/dev/null 2>&1; then
  sha256sum "$bin_dir/taf" "$bin_dir/taffish" "$bin_dir/taffish-mcp"
else
  shasum -a 256 "$bin_dir/taf" "$bin_dir/taffish" "$bin_dir/taffish-mcp"
fi
```

<a id="linux-runtime"></a>

## Linux reports the version but queries fail

The x86-64 Linux package for 0.13.2 includes the Han Lisp 0.5.1 process launcher; no C compiler is needed. In addition to glibc 2.17+, secure random bytes require `getrandom`. Supervised and background processes need `memfd_create` with file sealing, access to `/proc/self/fd` and permission to load the embedded module. Kernel version alone does not establish compatibility.

Try the query or invocation preview under your normal account. For non-ASCII paths, use a UTF-8 locale and check `taf config path --user`. On minimal images, if a BusyBox `mktemp` symlink prevents `taf run` from creating a temporary directory, try standalone GNU Coreutils commands.

## `taffish` Cannot Find Runtime Libraries On macOS

The Apple Silicon builds for 0.12.0 and 0.13.0 through 0.13.2 link only to macOS system libraries and require macOS 15 or later. If you see a missing `libzstd`, use `command -v` to check for an older or locally built program.

The published 0.11.0 Apple Silicon binaries do depend on Homebrew `zstd`.
Keep it until the upgrade finishes. Without a receipt, the installer may need to run the old commands to identify them. For 0.11.0 only, try:

```sh
brew install zstd
```

Then retry:

```sh
taffish --version
taffish-mcp --version
taf doctor
```

Installing this library does not make older macOS versions supported. If a browser download passes verification but reports `candidate smoke test failed: taf --version`, look for a system warning. The message alone is inconclusive. GPG does not establish Apple signing or notarization. Follow site policy and [prepare matching files in the terminal or offline](quick-start.en.md#install).

## `taf update` Fails

If the main index fails, `taf update` exits 1 and keeps the old index. If only the optional catalog manifest fails verification, the CLI warns and still exits 0 when the main index succeeds. Check which file failed, the site and the scope before investigating the network.

Try:

```sh
taf update
taf update --url INDEX_URL
```

To switch mirrors persistently, inspect and back up the config first. `--force` replaces existing settings:

```sh
taf config --user
taf config path --user
taf config init --user --china --force
taf update --user
```

The generated China profile changes the index URL and rewrites canonical GitHub
app repository URLs to the configured mirror when `taf install` clones apps.
For an internal Git service, edit `config.toml` and point `[index].url` and
`[[source.rewrite]].to` at the internal mirror.

If your network requires a proxy, configure your shell, Git, or system proxy
outside TAFFISH.

Mirror config does not automatically mirror container registries. If an app
uses GHCR, the machine running the app still needs access to that image source.

<a id="app-help"></a>

## An App runs but has no parameter help

A successful install does not guarantee a description. Run `taf update` in the same scope. For example, with AGAT installed, check the index recommendation, active local copy, differences and update preview in order:

```sh
taf info agat 1.7.0-r1 --json
taf which agat 1.7.0-r1 --json
taf outdated --json
taf upgrade --interfaces agat 1.7.0-r1
```

For system installations, add `--system` throughout. If the index explicitly recommends no description, reinstalling cannot supply one. If a source or digest fails verification, keep the original and check the index source. Repeating an ordinary install does not refresh help. Add `--yes` to the last command only after review. See [App interfaces](app-interfaces.en.md).

If 0.13.0 `taf which` or `taf doctor` could not read a valid description with decimal values, as in some BEDTools and BEDOPS releases, check the same installation with 0.13.1 or later. If the error persists, check the actual source and digest.

## `taf install` Cannot Find An App

First update the local index:

```sh
taf update
```

Then search:

```sh
taf search KEYWORD
taf list --online
```

Search includes keywords and categories of the recommended release. For an older release, use the package name with `taf info`, then [pin your selection](quick-start.en.md#pin). Check whether you meant to query `--user` or `--system`.

If a repository was just published, wait for the `taffish-index` automation to
run, or run the index automation manually if you maintain the index.

Check the default recommendation with `taf info augustus`. If there is none, use `taf list --online --json` and choose a full ID from the package’s `versions`. Upstream versions match exactly, not by range or fuzzy search.

If the full `version_id` itself starts with lowercase `v` (such as `v0.1.0-r1`), use `vv0.1.0-r1` as a separate version argument. The parser removes one tag prefix. For an upstream-only query, keep `v0.1.0`. Run `taf info APP vv0.1.0-r1 --compact --json`, check that `version_id` is `v0.1.0-r1`, then reuse the returned `selector`. The App name alone selects the recommended release.

The following commands perform an installation. The first two require a recommendation; the last two pin the same release. Choose one and add `--dry-run` after `install` to review it first. If `taf list` already shows that release, skip both steps: an ordinary install rejects an existing release even with `--dry-run`.

```sh
taf install augustus
taf install taf-augustus
taf install augustus 3.5.0-r1
taf install taf-augustus-v3.5.0-r1
```

## Diagnose Or Repair An Existing Install

Confirm the account, scope and exact release. For example, `taf which --user --json fastqc 0.12.1-r1` checks your personal installation. If the command fails, read stderr before trying to parse JSON. The message `app version is not installed` refers only to that version in the selected scope.

In [MCP](taffish-mcp.en.md), `unavailable/not-installed` means that release is absent in the requested scope. For `unavailable/inspection-failed` the check was incomplete. Verify directory permissions and receipts before deciding whether to repair anything.

Start by inspecting the **same scope** you installed into:

```sh
taf doctor index --user
taf doctor hub augustus --user --verbose
```

Both checks are offline and read-only; omit the app name to inspect all local
installations or use `--json` for full details. For shared installations use
`--system`. A missing old build manifest can be `unverified` without damage.
Check the reported path and issue: a broken shortcut need not mean the
versioned wrapper is broken. Back up intentional changes before repairing.

Preview an exact version (replace the example with one you actually installed)
or select a batch:

```sh
taf install augustus 3.5.0-r1 --repair --user --dry-run
taf install --all --repair --user
taf install --all-installed --repair --user
```

For the exact target, **removing `--dry-run` applies it**. The two batch forms
instead default to preview and require `--yes` to apply: `--all` considers only
already-installed index recommendations; `--all-installed` includes historical
installed versions. Neither installs missing versions or dependencies, upgrades,
or prunes. Verified Apps skip rebuilding but may still get new or updated descriptions. A blocked target prevents the batch
from starting; private or unknown sources, custom launchers and unsafe paths
are not overwritten. A rebuild requires matching identity and a pinned commit.
Repair cannot be combined with `--force`, `--from` or `--prune-old`.
If an operation was interrupted, keep the journal and backups for review;
do not delete them to force another run. Earlier successful repairs are not a
single atomic transaction with later ones.

## GitHub Authentication Or Publish Fails

`taf publish` does not sign you in to GitHub. Check the local Git repository
and your GitHub CLI login before retrying:

```sh
git remote -v
git status
gh auth status
```

Confirm that `[repository].url` in `taffish.toml` names the intended repository
and that your account has access. An authentication error is not evidence that
the repository is missing.

- **Check the project:** Even previews and tag-only publication require a `ready` English `help-v1` description in `docs/interface.cwl` matching the full packaging version. A nested App needs its own Git working tree rooted at the directory containing `taffish.toml`.
- **Before the first publish:** Choose the [release channel](app-developer-guide.en.md#publish)
  and preview your intended options with `--dry-run`. Add `--prompt` if Git
  needs to ask for credentials in the terminal. Include `--create-repo --public`
  only if you have confirmed the repository is missing and want to create it publicly.
  Do not use `--yes` to test authentication.
- **If `release.md` is rejected:** With `--release`, the first line supplies the
  publish commit summary; the full file becomes the GitHub Release notes. Since
  0.8.1, the first line cannot be the placeholder `TODO` or `TODO: release summary`;
  the word `todo` inside a real summary is accepted.

<a id="publish-retry"></a>

**Can I change options after `taf publish --yes` fails?** First check commits, tags and Releases in Git and on GitHub. Then check the publish journal in the TAFFISH user home used for this attempt. The second line illustrates `example/my-tool` at tag `v0.1.0-r1`:

```text
${TAFFISH_USER_HOME:-$HOME/.local/share/taffish}/history/publish/<owner>--<repo>/<tag>.json
${TAFFISH_USER_HOME:-$HOME/.local/share/taffish}/history/publish/example--my-tool/v0.1.0-r1.json
```

- **A new publish failed its initial repository check.** In 0.13.2 the transaction starts only after this check passes, before building or changing the local Git repository. A failure event in history is not a transaction. If none was created, correct the options and preview again. For example, add `--create-repo --public` only for a confirmed missing repository you are authorized to create publicly. Review before executing.
- **An existing journal, including one from 0.13.1.** A failed preflight preserves it. Keep the original repository, channel, build and repository creation options and `release.md` even when `commit` is empty. If you omitted `--create-repo`, restore access or, if authorized, manually create the missing repository and verify visibility and release protections. Preview without `--yes`. After review, resume with the original command; matching steps are skipped.
- **Another publish is in progress.** In the same TAFFISH user home, a second concurrent `--yes` for the same repository and tag stops with `[publish:conflict]` before reading the journal. Wait for the first command and check its result. Leave the `.json.lock` file in place; it can remain after the lock is released. Dry runs take no lock, write no transaction or publish history and reserve no channel.

Stop on a conflicting commit, tag or Release. Do not delete the journal to change options. A missing or damaged journal does not authorize overwriting remote objects.

## GHCR Image Pull Fails

The app may install successfully but fail at runtime if its image cannot be
pulled.

Scripts generated by 0.13.2 send automatic pull output to stderr. A failed pull stops the script before the container’s `run` or `exec`: Docker and Podman preserve the `pull` exit code; Apptainer returns 1. If pull progress appears in data, check for [old scripts](#old-output) and redirections such as `2>&1`. Retry the failing command on its own and check its exit status immediately. An outer pipeline may report only the last command’s status.

Check:

- the image name in `taffish.toml`;
- the image tag matches `<version>-r<release>`;
- the GHCR package is public;
- the runtime machine can access `ghcr.io`.

Manual test:

```sh
docker pull ghcr.io/taffish/APP:VERSION-rRELEASE
podman pull ghcr.io/taffish/APP:VERSION-rRELEASE
```

<a id="run-streams"></a>

## `taf run` sees no input or output is missing

Since 0.13.2, `taf run` passes nonterminal stdin, stdout and stderr through byte for byte. Supply input through a pipe or file redirection; terminal input still reads as EOF. Each closed standard stream is connected separately to `/dev/null`. Closed input reads as EOF and closed output is discarded. Check the outer pipeline, redirection order and generated script, especially for `< file` replacing pipe input at the receiver.

## Docker Permission Denied

Check that you are connecting to the intended Docker service. Only if site administrators authorize access to that service, add the current Linux user to the `docker` group:

```sh
sudo usermod -aG docker "$USER"
```

Then log out and log back in.

Test:

```sh
docker run --rm hello-world
```

## Podman Machine Or crun Errors

On macOS, Podman runs through a Linux VM. If Podman is not reachable:

```sh
podman machine list
podman machine start
```

If you see an error like:

```text
crun: create keyring ... Disk quota exceeded
```

the problem is usually Podman/crun state or a Linux kernel keyring quota, not
the TAFFISH app. The message does not necessarily mean that the filesystem is
full. Podman/crun may create keyrings for containers, and TAFFISH workflows can
start many short-lived containers when they compose several taf apps. That
pattern can expose a low per-user keyring quota.

On Linux, or inside the Linux VM used by Podman Machine on macOS, inspect the
current limits and key usage:

```sh
sysctl kernel.keys.maxkeys kernel.keys.maxbytes
cat /proc/key-users
```

On macOS, enter the Podman VM first:

```sh
podman machine ssh
```

If the key quota is too small for your workload, an administrator can raise it.
These values are examples, not universal defaults:

```sh
sudo sysctl -w kernel.keys.maxkeys=20000
sudo sysctl -w kernel.keys.maxbytes=2000000
```

For a persistent Linux setting:

```sh
sudo tee /etc/sysctl.d/99-taffish-podman-keyring.conf >/dev/null <<'EOF'
kernel.keys.maxkeys = 20000
kernel.keys.maxbytes = 2000000
EOF

sudo sysctl --system
```

Choose limits according to your local policy, user count, and workload. On
shared servers, ask the system administrator before changing kernel sysctl
settings. For background, see the Linux kernel key service documentation and
your Podman/Linux vendor documentation.

Check and clean carefully:

```sh
podman system df
podman ps -a
podman container prune
podman machine stop
podman machine start
```

More aggressive cleanup:

```sh
podman system prune
```

Only if you are sure unused images and volumes can be removed:

```sh
podman system prune -a --volumes
```

## Apptainer Missing `mksquashfs`

When Apptainer converts Docker/OCI images to SIF, it may need `mksquashfs`.

Install:

```sh
sudo apt-get install -y squashfs-tools
```

If Apptainer repeatedly converts SIF to a temporary sandbox, install:

```sh
sudo apt-get install -y squashfuse
```

Optional packages that remove common warnings:

```sh
sudo apt-get install -y fuse2fs gocryptfs
```

## Apptainer Says `no writable apptainer image directory found`

`taf install --system` installs a shared launcher without pulling the Apptainer image. At run time, TAFFISH looks for a matching SIF filename in this order by default:

```text
${TAFFISH_SYSTEM_HOME:-/opt/taffish}/images/sif
${TAFFISH_USER_HOME:-$HOME/.local/share/taffish}/images/sif
```

A cache hit does not require a writable directory. Only if both lookups fail does TAFFISH check the same locations in order for a writable directory or an existing writable parent in which to create the `sif` directory. This error means it found nowhere to write the image.

As the regular user who runs the app, create any missing personal directories, then retry the original command:

```sh
taf doctor --init --user
```

If the error persists, check that account’s `TAFFISH_USER_HOME` and directory permissions. Do not run an app with `sudo` to populate the cache: even `-- --help` runs code from the image. For shared images, ask the administrator to prepare a verified SIF as described in [Apptainer on shared systems](system-administration.en.md#apptainer-on-shared-systems).

## Build Backend Rejects Apptainer

`taf run --backend` can use:

```text
docker, podman, apptainer
```

But `taf build --image --backend` currently accepts image build backends:

```text
docker, podman
```

For a project that declares an image and Dockerfile and forwards `--help`, this works:

```sh
taf build --image --backend docker
taf run --backend docker -- --help
```

This is not valid for image building:

```sh
taf build --image --backend apptainer
```

## `taf check` Rejects `[smoke]`

Starting with TAFFISH `0.8.0`, containerized apps must provide real `[smoke]`
metadata. `taf check` validates this metadata but does not run the smoke
commands locally.

Common causes:

- `[smoke]` is missing for a project that declares `[container].image` or
  `[container].dockerfile`.
- `exist` and `test` are both missing or empty.
- The default `TODO` placeholders from `taf new --tool --docker` were not
  replaced.
- `backend` is not one of `docker`, `podman`, or `apptainer`.
- `timeout` is not a positive integer.

Minimal example:

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

`backend` and `timeout` can be omitted when their defaults are fine. Keep smoke
checks cheap and deterministic. After the image is pushed, check the Index build
report: a **required** smoke failure blocks the new version from entering the
index; an **advisory** failure identifies the affected backend without blocking
an otherwise eligible version.

## Smoke Command Fails Because Of Nested Quotes

Smoke `test` entries are TOML strings and are executed through `sh -c` inside
the smoke container. When a command itself needs quotes, prefer single quotes
inside the shell snippet:

```toml
[smoke]
test = ["python -c 'import vina, rdkit, meeko, gemmi, prody'"]
```

TOML basic string escapes such as `\"` are valid, but deeply nested quoting is
harder to review and easier to copy incorrectly. If the index report shows a
Python `SyntaxError` where the code appears to start with an unexpected quote,
check the quoting in `[smoke].test` first.

## Option Is Handled By The Wrapper Instead Of The Tool

Use `--` before upstream options:

```sh
taf-my-tool -- --help
taf run -- --help
```

Without `--`, options such as `--help`, `--version`, or `--compile` may be
handled by the TAFFISH wrapper.

Both examples run directly. Preview the first with `taf-my-tool --compile --help`, omitting the launcher’s `--`. Inline calls insert `--compile`; omit the separator there too. Keep any `--` required by the upstream tool. If `taf-my-tool -- sample.fa` tries to execute `sample.fa`, check [command mode](taf-script-tutorial.en.md#wrapper-calls). For this example use `taf-my-tool my-tool sample.fa`.

For split paths or syntax errors at parentheses, inspect the shell text built by `::*ARGV*::` or command mode. Quoting in the calling shell alone may not preserve a value through the next shell. Check the argument count, order and values at the receiver. Passing `sh -n` on the outer script does not validate the Bash body inside a container.

## `exec`: Executable File Not Found

Do not write this in a simple container wrapper:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
exec my-tool ::*ARGV*::
```

Depending on the generated runtime, `exec` may be passed to the container as the
executable name. Since `exec` is a shell builtin, the container runtime can fail:

```text
exec: "exec": executable file not found in $PATH
```

Use:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

## Tool Exists In The Image But Is Not Found

Symptom:

```text
my-tool: executable file not found in $PATH
```

or, for a concrete app:

```text
augustus: executable file not found in $PATH
```

If the tool is installed in the correct image, check your host working directory. By default, the ordinary CLI mounts your home and current working directories at the same paths in the container and keeps the current working directory. A mount hides the image contents at that path.

Risky host working directories include:

```text
/bin
/usr/bin
/usr/local/bin
/lib
/usr/lib
/opt
```

For example, if the image installs `augustus` under `/usr/bin`, and you run
`taf-augustus` while the host current directory is `/usr/bin`, the bind mount may
cover the container's original `/usr/bin`. The container then starts, but the
tool that used to be in `/usr/bin` is hidden.

Fix:

```sh
mkdir -p ~/work/taffish-runs/augustus-test
cd ~/work/taffish-runs/augustus-test
taf-augustus -- --help
```

Changing to a project, data or scratch directory avoids hiding system paths, but it does not remove the [home directory mount](security-model.en.md#container-runtime-boundaries).

## Container Image Exists In One Backend But Not Another

If you build an image with Docker and run with Podman, Podman may not see the
Docker image.

Use the same backend for building and running. If you [reuse an existing image](container-apps.en.md#local-testing) without a Dockerfile, skip the build and check that the selected backend can access that image:

```sh
taf build --image --backend docker
taf run --backend docker -- --help
```

or:

```sh
taf build --image --backend podman
taf run --backend podman -- --help
```

`taf run --backend` takes precedence over `TAFFISH_CONTAINER_BACKEND`. Since 0.13.2, the request propagates through automatically compiled `[[taf: ...]]` calls, even below a parent with no container. Tags including `container` (even `<docker/container:...>`) use that selection or fail compilation if unavailable. To override it in a child, name only specific backends, such as `<taf-app:podman:...>`. Handwritten shell calls do not inherit the request; `taf run -- --backend docker` passes the option to the App.

For installed `taf-*` commands or direct `taffish` compilation, `taf run
--backend` is not involved. Set
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` when you need a generic
`<container:...>` tag to use a specific backend:

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
```

This still does not override explicit `<docker:...>`, `<podman:...>`, or
`<apptainer:...>` tags.

If the problem is not backend selection but one-off runtime policy, use
backend-specific runtime argument variables instead. For example, on an ARM host
that needs to run an amd64 Docker/Podman image:

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
```

Use these variables for local policy only. If an app itself needs backend-specific
flags, such as GPU access for normal operation, the app source should declare
them with `$@[target: args]`.

## Where To Get More Context

Start with the [TAFFISH Quick Start](quick-start.en.md) or, for a shared
deployment, [TAFFISH System Administration](system-administration.en.md).

Useful commands:

```sh
taf doctor
taf config
taf history
taf which APP_OR_COMMAND
taf info APP_OR_COMMAND
```

For app projects:

```sh
taf check
taf compile -- --help
taf run -- --help
```
