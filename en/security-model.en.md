# TAFFISH Security Model

[English](security-model.en.md) | [中文](../zh/security-model.cn.md)

Check three things separately: whether the download matches the release manifests, whether the installed App matches the chosen release, and who may read data or start a job. No one check answers all three.

This guide covers TAFFISH 0.13.2. Older guides: [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/security-model.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/security-model.en.md). See [Quick start](quick-start.en.md#install) for platform requirements and installation commands pinned to this release. To let an assistant inspect a project, start with [read-only access](#mcp-and-ai-safety-boundaries).

## Table Of Contents

- [Scope](#scope)
- [Source Code And Vulnerability Reports](#source-code-and-vulnerability-reports)
- [Release Payload Integrity](#release-payload-integrity)
- [Installer And Mirror Behavior](#installer-and-mirror-behavior)
- [Hub Index Trust Gate](#hub-index-trust-gate)
- [Local Install Verification](#local-install-verification)
- [Container Runtime Boundaries](#container-runtime-boundaries)
- [MCP And AI Safety Boundaries](#mcp-and-ai-safety-boundaries)
- [User Recommendations](#user-recommendations)
- [Current Limitations](#current-limitations)
- [Where To Read Next](#where-to-read-next)

## Scope

Check the local commands (`taffish`, `taf` and `taffish-mcp`), installer and release files, Hub Index, App sources and images separately. For an assistant, also check the Skill it loads, the MCP connections it uses and the permissions granted by the client and host.

The sections below identify which files are checked and which observations come from metadata. Access to source repositories, registries and container engines depends on the host and its configuration.

## Source Code And Vulnerability Reports

The local TAFFISH CLI/compiler implementation is open source in
[taffish/taffish](https://github.com/taffish/taffish) under Apache License 2.0.

Report suspected vulnerabilities privately to [security@taffish.com](mailto:security@taffish.com) following the [security policy](https://github.com/taffish/taffish/blob/main/SECURITY.md). Include the version, OS and architecture, affected command or component, minimal reproduction steps and impact. Remove credentials, private paths and sensitive data first.

## Release Payload Integrity

### Per-program verification in 0.11.0

The 0.11.0 release payload includes:

```text
target/SHA256SUMS
target/SHA256SUMS.asc
target/TAFFISH-RELEASE-KEY.asc
```

The **0.11.0 installer** checks each selected binary against `SHA256SUMS`
before replacing commands when installing from official GitHub/Gitee raw
sources in the default `auto` mode. It also verifies the manifest signature
when the signature, release key, `gpg`, and `gpgv` are available. Older
installer scripts have their own verification policy.

<a id="platform-archives-in-the-0120-candidate"></a>

### Platform archives in 0.12.0

Starting with [0.12.0](https://github.com/taffish/taffish/releases/tag/v0.12.0),
official platform archives use two verification layers:

1. Before extraction, check the complete archive against the adjacent
   `ARCHIVE-SHA256SUMS`; signature verification uses `ARCHIVE-SHA256SUMS.asc`
   and `TAFFISH-RELEASE-KEY.asc` according to the selected verification mode.
2. After extraction and before installation, check the three programs against
   the package's `target/SHA256SUMS`, with its own signature and release key.

This applies to packages selected with `--local` or recognized by their
standard platform filename, including packages supplied through a mirror,
`--url`, or `--archive`. Both checksum manifests are required in `auto` mode.
Other custom bundles and explicit binary URLs do not automatically receive
this archive-level protection.

Starting with the 0.13.0 platform packages, the archive check covers the bundled Skill, its scripts and the runtime notices. The inner manifest checks only the three program files selected for the platform. The installer creates the service binding and discovery links locally. [Verify the Skill copy](agent-skill.en.md) your client loads. Neither `--skill-links none` nor `--no-skill` disables an existing link.

### Verification modes

| Mode | Required checks |
| --- | --- |
| `auto` (default) | Checksums for official raw installs and both layers of recognized platform packages. Signatures are also checked against the pinned release key when the signature, key, `gpg`, and `gpgv` are available. Other custom sources without a program manifest can produce a warning and an unverified installation. |
| `sha256` | Checksums are mandatory for every applicable layer; signatures are not required. |
| `gpg` | Checksums and valid signatures from the pinned TAFFISH release key are mandatory for every applicable layer. Missing verification material or tools causes failure. |
| `none` | Explicitly disables verification; it is not an equivalent fallback. |

`auto` does not guarantee signature verification. For an offline install with signature checks, obtain the installer through a trusted channel. Keep the platform archive, both archive verification files and the release key beside the saved installer.

**On Linux, read the [runtime terms](system-administration.en.md#local-installation-and-runtime-terms) first.** The installer checks `licenses/LISPWORKS-RUNTIME.txt` in the selected package, including on a same-version reinstall. For `TAFFISH-LW-RUNTIME-2`, installing or using TAFFISH means you accept the terms. The installer shows a notice and continues without prompting. Revision 1 and unrecognized terms require explicit acceptance. You can inspect the terms without running the programs or installing anything.

```sh
sh install-taffish.sh --local --verify gpg --show-runtime-license
```

Proceed with the personal install only if you agree and have authority to accept the applicable terms.

```sh
sh install-taffish.sh --local --verify gpg --user
```

In the [installation receipt](troubleshooting.en.md#receipt) `install-receipt.toml`, `archive_verification` records the archive check and `verification` records the lower level of the two checks. For Linux platform packages, `runtime_license_acceptance` records `installation` by default for revision 2, `flag` for `--accept-runtime-license` or `terminal` for an explicit terminal response. The installer rejects symlinks as receipts, including dangling links.

On macOS, a successful GPG check leaves Apple code signing and notarization requirements unchanged. macOS may still block a browser download when the installer checks the commands.

Important boundaries:

- a payload hash or signature does not authenticate the installer fetched by
  `curl | sh`;
- checksums alone detect mismatches but do not authenticate a manifest obtained
  from the same untrusted source as the payload;
- the current release process is not a reproducible-build claim;
- the current release process is not a GitHub Actions provenance or artifact
  attestation claim.

For high-security installation, obtain the pinned installer and the release-key
fingerprint through a separately trusted channel. Inspect the installer, compare
the key fingerprint before trusting it, and verify the payload before installation.

## Installer And Mirror Behavior

`--version` pins the payload. To pin the installer too, independently verify and inspect the script from the same tag. The 0.13.2 GitHub installer tries Release assets first. It retries GitHub raw on the same tag only when a required file is unavailable. A checksum mismatch, invalid signature or incorrect key fingerprint stops installation.

For a standard personal installation in an interactive Bash or Zsh terminal, the installer appends `PATH` settings as needed. System and custom installations use manual setup. Preview the scope, paths, Skill and configuration with `--dry-run`. Pass `--no-modify-path` to manage startup files yourself. This preserves existing entries and saves your preference. To undo setup, inspect your startup files and remove only the installer block from `# >>> TAFFISH PATH >>>` through `# <<< TAFFISH PATH <<<`, including both markers. Keep your own changes. [Check command paths](troubleshooting.en.md#path)

Upgrades and changes of download site preserve existing settings by default. The installer's `--config-profile china --force-config` replaces the entire configuration file, including custom settings, with the China profile. Use it only for an intentional reset after making a backup. The `--force` option permits replacing a command of unknown origin and cannot reset configuration.

Before replacement, the installer compares an existing command with the incoming program or the digest recorded for its scope. For a legacy installation without a receipt it can run the existing command with `--version` and check the exact name and version format. Investigate a conflict before using `--force`. If a staged program fails its version check, the installer removes the staged files and leaves the previous commands and receipt intact. If a later replacement fails, it attempts to restore them. Preserve any recovery directory named in a warning.

The Gitee installer and China mirror profile are intended to improve access
when GitHub raw URLs are slow or blocked. Mirror configuration can rewrite:

- the index URL used by `taf update`;
- app repository clone URLs used by `taf install`.

Mirror configuration does not automatically mirror container registries.
Container images, often hosted on GHCR, must still be reachable by the machine
that runs the app.

Default Gitee downloads on macOS reassemble the parts before verifying the complete archive. The `.parts` manifest checks transport integrity; it does not replace the signed archive manifest. `--local` skips the online index update but retains the selected payload verification policy.

## Hub Index Trust Gate

TAFFISH Hub uses a static index generated by `taffish-index`. The first command downloads the index to your personal cache. The next two look up FastQC in that cache. The last command only previews installation. Skip it if you already have this version installed in your user scope.

```sh
taf update --user
taf search --user fastqc
taf info --user fastqc 0.12.1-r1
taf install --user --dry-run fastqc 0.12.1-r1
```

For each app version, the index can record:

- app repository and release tag;
- `source.commit`;
- dependency metadata;
- platform constraints;
- container image reference;
- container digest and platform metadata;
- `[smoke]` metadata and smoke result;
- `trust.status`.

For new containerized versions, the intended index pipeline is:

1. Scan app repositories and release tags.
2. Read `taffish.toml`.
3. Validate required app metadata.
4. Inspect the container image digest and platforms.
5. Run the configured required and advisory smoke checks.
6. Accept new versions that pass the required gates. An advisory backend
   failure is reported but does not on its own prevent installation.

Acceptance is distinct from the default install recommendation: an accepted
prerelease can be installed explicitly but is not the default. Inspect required
and advisory failures in:

```text
index/reports/latest.json
index/reports/<timestamp>.json
```

Existing checks can be reused when evidence identity and policy match. Regenerating the index does not mean retesting every platform. Check the backend, platform, check time and image digest. Smoke tests do not establish suitability for your data or scientific validity.

## Local Install Verification

When the local index provides `source.commit`, `taf install` verifies that the
resolved app source is at the expected Git commit and that the resolved source
worktree is clean before building the installed command wrapper.

This is especially important with source rewrite rules:

```toml
[[source.rewrite]]
from = "https://github.com/taffish/"
to = "https://gitee.com/taffish-org/"
enabled = true
```

The clone URL may be rewritten to a mirror, but the checked source must still
resolve to the commit recorded in the index and remain unmodified. This makes
mirror-based installs more auditable without rewriting app source records in the
index.

`taf install --from <PROJECT-DIR>` is a local/private installation path. It can
preserve local smoke metadata, but it is not the same as being accepted by the
public Hub index trust gate.

TAFFISH `0.10.0` adds local package-maintenance commands that operate on local
install metadata and the current local index:

```sh
taf outdated
taf upgrade
taf prune
```

`taf upgrade` and `taf prune` are conservative by default and require explicit
confirmation such as `--yes` before they modify local app source or wrapper
files. Public-index upgrades do not silently replace local/private apps
installed with `taf install --from`.

With 0.11.0, `taf doctor index` checks the cached index, and `taf doctor hub`
checks local installation evidence without fetching, repairing or running apps.
A legacy install missing its build manifest is **unverified**, not necessarily
corrupt; a verified install proves local consistency, not an official origin.
See [Troubleshooting](troubleshooting.en.md) before attempting an explicit repair.

## Container Runtime Boundaries

The ordinary CLI runs containers through Docker, Podman or Apptainer. **Changing to a scratch directory does not isolate your home directory.** A `readonly` MCP connection cannot launch apps and does not restrict commands in a separate shell. The isolation described below applies only to approved jobs run by the [controlled MCP runner](#mcp-and-ai-safety-boundaries).

Important runtime facts:

- containerized apps execute code from the declared container image;
- by default, the ordinary CLI mounts your home and current working directories at the same paths in the container, without marking them read-only. Programs in the container may read or modify files in both directories, subject to backend and file permissions;
- Apptainer’s `--no-home` disables its automatic home mount. By default, TAFFISH still mounts your home explicitly with `--bind`. If that mount already covers your working directory, TAFFISH omits the separate bind for it;
- running from host system directories such as `/usr/bin`, `/usr/local/bin`,
  `/lib`, or `/opt` can hide important paths inside the image;
- container registry access is separate from Git/index mirror access.

For app authors, smoke checks should be:

- short;
- deterministic;
- safe to run in CI/index automation;
- independent of large user datasets;
- focused on proving that the expected executable exists and a minimal command
  can run.

Run apps from project, data or scratch directories. Use the launcher’s `--compile` option to inspect the image and mounts first. If the image must not have access to personal files, use an isolated account or environment.

In 0.13.2, automatic mount paths and the container working directory are shell-quoted to protect spaces and brackets. This neither narrows mount permissions nor escapes substitutions in your own commands. Check [how the wrapper passes arguments](taf-script-tutorial.en.md#wrapper-calls) and keep untrusted text out of shell commands.

## MCP And AI Safety Boundaries

### Check each connection first

**For read-only access, connect only to a verified `readonly` service.** The default `classic` service also reports execution as disabled, but permits management writes.

- **CLI:** `taf` and installed launchers use the caller’s OS permissions, independently of MCP mode. `taf install APP` performs an installation. Add `--dry-run` for a preview. Permission to inspect does not imply permission to download, modify or execute.
- **[Bundled Skill](agent-skill.en.md):** The assistant can use public documentation alone. With permission it can query the local CLI, use a registered MCP connection or, with shell access, start a separate stdio service through `scripts/mcp.sh`. The script inherits its launch environment and runs as the caller even on a system installation. Skill installation leaves native MCP settings unchanged.
- **[MCP clients](mcp-clients.en.md):** Launch the trusted absolute path to `taffish-mcp`. Set `TAFFISH_MCP_MODE=readonly` in each process’s launch environment, reconnect and check each connection. Tool arguments cannot switch modes. Unknown mode values fall back to read-only.

Call `taffish_get_version`. Check the workspace, installation roots and scope (default `user`; query `system` separately for shared Apps). Confirm `mode=readonly`, `management_enabled=false` and `execution_enabled=false`. Check `tools/list` for the absence of management writes and run tools. Older servers may omit the mode. If read-only access is required and cannot be confirmed, stop using that connection. Recheck after upgrading or rolling back. With `includeIdentity=true`, compare `identity.disk_sha256` with `identity.receipt_mcp_sha256`. The separate `receipt_sha256` hashes the receipt itself. These observations authenticate neither the running process in memory nor the publisher.

### Which operations write

All modes support inspection, compilation and previews. Compilation can return shell text without executing it, pulling images or starting containers. Use `taffish_plan_install` and `taffish_plan_uninstall` for previews. Neither accepts `dryRun`. Check full versions, scope, path replacements and direct dependencies. A failure during an actual batch does not roll back earlier changes.

- `readonly` disables management writes and execution on this connection. It does not constrain the assistant’s other file tools, terminal or network access.
- `classic` permits five management operations, each requiring appropriate authorization. `taffish_install_app` and `taffish_uninstall_app` default to `dryRun: true` and apply changes only with `false`. `taffish_update_index`, `taffish_create_project` and `taffish_build_project` write locally. Even an `up_to_date` Flow build may have synchronized dependencies in `taffish.toml`, removing stale entries and comments.
- `execute` disables management writes. Review requests, approved launches and receipt queries require a configured local runner. Run state, logs and artifacts are written locally.

MCP does not expose arbitrary host shell access, direct `taf run`, `taf publish`, or image builds or pushes. Inspecting smoke metadata does not run smoke checks. Updating installed help separately, repairing Apps and publishing require separate CLI authorization. Respect a denial across all entry points.

### Where data goes

Use only public terms for Hub searches. `taf update` refreshes the index and tries to verify the catalog manifest when declared. In `classic`, `taffish_update_index` needs explicit `syncInterfaceCatalog: true` to sync the v2 manifest. Neither refresh changes installed help. Actual installation may fetch a ZIP for the selected release; a preview does not. An index recommendation, cached archive, [active local description](app-interfaces.en.md) and execution permission are distinct.

Local stdio describes the link between server and client only. Even read-only queries can return source, paths, configuration and history. Check which account the server uses and what the client forwards to a model or retains. Keep credentials out of arguments. Treat App descriptions, examples, generated shell and process output as untrusted data.

**Get permission before reading personal history.** `resources/list` only lists resources. Calling `resources/read` on `taffish://history` returns the 20 most recent personal entries. History can include arguments and working directories for both personal and shared Apps. For `taffish_list_history`, omit `scope` or use `user`. The tool rejects `scope=system` and `systemHome`. Only `classic` accepts `userHome` for this query. If the user asks for system history, stop when the request is rejected.

### From preview to personal approval

Enable controlled execution only on a trusted single-user host where the assistant cannot alter review state, trusted programs or policy. If the assistant controls an arbitrary shell under the same account, the approval terminal or the review directory, independent approval cannot be guaranteed. Different service names or a private directory alone are insufficient. Stay in read-only mode if you cannot isolate those privileges.

1. **Check the environment.** `TAFFISH_MCP_RUNNER` must point to the same trusted executable that starts the server. Set `TAFFISH_MCP_STATE` to the canonical absolute path of an existing directory owned by the server account with permissions exactly `0700`. The state directory and workspace must be distinct, and neither may contain the other. Only local Docker or local Linux Podman with a verified local image ID is supported. The runner uses read-only input copies in a fresh `/work`, with no network, image pulls, host project or home mounts, Apptainer or nested containers. These restrictions do not govern ordinary CLI runs.
2. **Check the plan.** Call `taffish_check_execution` on the execution connection. `checked` is preliminary. Query the installed App again on that connection and preserve `scope`, `appRef`, `interfaceSha256` and `provenanceSha256`. `taffish_plan_invocation` does not run the job. Only `help-v1` App entries with `dispatch=program` can enter review. `host` and `flow` are preview-only. Files, projects and certain other cases additionally require `TAFFISH_MCP_ALLOW_CODE=1` at launch. This cannot override checks. For `executionEligible=true`, inspect the frozen plan with `taffish_get_plan_summary`.
3. **Approve personally.** `taffish_request_run_review` takes only the original `planId` and `requestKey`. It never starts a task. In an independent terminal in the same workspace, the user personally runs `"$TAFFISH_MCP_RUNNER" approve PLAN_ID` with the same runner and state directory. Check the entire program, arguments, input digests, outputs, image, resource limits and expiry. Type the requested digest prefix only to approve. An assistant, automation or client confirmation dialog cannot approve for you.
4. **Start and check receipts.** Use `taffish_get_run_result` on the original connection. Only when `executionStatus=awaiting_approval` and `approvalStatus=approved` should the client call `taffish_start_approved_run` with the original `planId` and `requestKey`. Each plan can start at most once. Never poll with legacy `taffish_run_plan`; it can launch work. Replan and repeat review after an input, source, image or policy change, or if the plan becomes invalid.
5. **Verify results.** After disconnection, query the receipt first. Never automatically retry `unknown` outcomes. Have an operator verify that the container and process stopped. Check `executionStatus`, `exitCode`, `artifactStatus` and actual file contents separately. A zero exit can still leave missing files. Keep the state directory private: it contains source, parameters, logs and results. Never remove the last run’s receipt in isolation. See the [MCP guide](taffish-mcp.en.md).

## User Recommendations

For regular users:

- install from the official `taffish/taffish` repository;
- pin `--version` when reproducibility matters;
- run `taf update` before installing apps;
- prefer apps that appear in the official index over unreviewed local copies;
- inspect `taf info <app>` when digest, platform, smoke, or source metadata
  matters;
- run containerized apps from safe work directories.

For high-security environments:

- verify release checksums and GPG signatures manually;
- mirror both the index and app repositories internally;
- keep source rewrite rules explicit and auditable;
- use `source.commit` verification from the index;
- decide separately how container registries and images are mirrored or
  allow-listed;
- review index build reports, especially failed smoke or digest checks.

For app authors:

- use immutable `version-release` tags;
- avoid rewriting published release tags;
- provide real `[smoke]` metadata for containerized apps;
- keep Dockerfiles and app metadata in the same source repository;
- keep release notes clear through `release.md`.

## Current Limitations

When assessing this release, consider these limits.

- checksum-only verification is not signature verification; check the receipt
  rather than assuming that `auto` used GPG;
- official release binaries are manually built, not produced by a fully
  automated provenance pipeline;
- reproducible builds are not claimed yet;
- GitHub Actions artifact attestation is not claimed yet;
- container image trust still depends on the registry and image publication
  process;
- Gitee or internal mirrors improve access but do not remove the need for
  checksum, commit, and digest verification;
- the official Hub is curated, not an open self-service package registry.

Use the verification records for the exact package, image and platform you intend to run.

## Where To Read Next

- [What Is TAFFISH](taffish.en.md)
- [What Is TAFFISH Hub](taffish-hub.en.md)
- [TAFFISH Index JSON Specification](index-json-spec.en.md)
- [`taffish.toml` Specification](taffish-toml-spec.en.md)
- [TAFFISH MCP Guide](taffish-mcp.en.md)
- [Troubleshooting](troubleshooting.en.md)
- [taffish/taffish Security Policy](https://github.com/taffish/taffish/blob/main/SECURITY.md)
- [taffish/taffish Build From Source](https://github.com/taffish/taffish/blob/main/docs/dev/en/build-from-source.md)
