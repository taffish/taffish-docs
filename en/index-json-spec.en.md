# TAFFISH Index JSON Specification

[English](index-json-spec.en.md) | [中文](../zh/index-json-spec.cn.md)

TAFFISH Hub uses the index both to build the website and to distribute software.
`taf update` retrieves it. `taf info` and `taf install` read the local snapshot in
the selected scope. This guide covers the TAFFISH 0.13.2 client. For older clients,
see [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/index-json-spec.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/index-json-spec.en.md).

Current schema version:

```text
taffish.index/v1
```

## Table Of Contents

- [File Locations](#file-locations)
- [Top-Level Object](#top-level-object)
- [`counts`](#counts)
- [`packages`](#packages)
- [Select a release](#select-release)
- [Compact queries and repeatable selections](#compact-query)
- [Parameter help for one release](#interface-source)
- [Version Record](#version-record)
- [Meta](#meta)
- [Metadata Overrides](#metadata-overrides)
- [Container, Smoke, And Trust](#container-smoke-and-trust)
- [`commands`](#commands)
- [`repositories`](#repositories)
- [`warnings`](#warnings)
- [Build Reports](#build-reports)
- [Dependency Semantics](#dependency-semantics)
- [Upstream Omission Rules](#upstream-omission-rules)
- [Compatibility Principles](#compatibility-principles)

## File Locations

The `taffish-index` repository generates:

```text
index/index.json
index/packages/<package>.json
index/commands/<command>.json
index/reports/latest.json
index/reports/<timestamp>.json
```

Users download this by default:

```text
https://raw.githubusercontent.com/taffish/taffish-index/main/index/index.json
```

Since TAFFISH `0.2.0`, `taf` can read a different index URL from runtime config
or a one-off `taf update --url <INDEX-URL>` override. A mirrored index should
keep the same schema and canonical source records. Repository URL rewriting
belongs to local `taf` config, not to the index schema itself.

`index/index.json` is the complete index. A package shard contains that package’s
record directly. To resolve catalog bindings in a shard, read `interface_source`
from the complete index at the same commit.

`taf update` accepts a local path, a `file://` URL or HTTP(S).
It validates the main index, saves a snapshot and replaces `index/current.json`
in the selected scope. If validation fails, it exits 1 and keeps the previous
index. If the optional catalog manifest check fails after saving the index,
the command warns on stderr and still exits 0. This step downloads no per-release ZIPs.

## Top-Level Object

The main index must be a single UTF-8 JSON document of at most 128 MiB.
The root object must have `schema_version` set to `taffish.index/v1` and
objects named `packages` and `commands`. The updater rejects duplicate keys
at any depth, including keys that become identical after escape decoding.
The example also shows statistics and source fields supplied by the official index.

```json
{
  "schema_version": "taffish.index/v1",
  "generated_at": "2026-05-08T00:00:00Z",
  "organization": "taffish",
  "counts": {},
  "packages": {},
  "commands": {},
  "repositories": {},
  "warnings": []
}
```

Fields:

| Field | Type | Description |
| --- | --- | --- |
| `schema_version` | string | Index schema version. |
| `generated_at` | string | UTC generation time. |
| `organization` | string/null | Scanned GitHub organization. |
| `interface_source` | object, optional | [Verified catalog snapshot](#interface-source). |
| `counts` | object | Summary counts. |
| `packages` | object | Package index. |
| `commands` | object | Command-to-package index. |
| `repositories` | object | Repository-to-package index. |
| `warnings` | array | Build-time warnings. |

## `counts`

```json
{
  "packages": 12,
  "versions": 27,
  "commands": 12,
  "repositories": 12,
  "warnings": 0,
  "failed": 0,
  "advisory_failed": 0,
  "latest_advisory_failed": 0,
  "historical_advisory_failed": 0,
  "rejected": 0
}
```

Fields:

- `packages`: number of packages.
- `versions`: total number of version records.
- `commands`: number of commands.
- `repositories`: number of repositories.
- `warnings`: number of warnings.
- `failed` counts required check failures recorded in the build report.
- `advisory_failed` is the sum of `latest_advisory_failed` and `historical_advisory_failed`. The former includes current candidates and unclassified advisory failures. The latter covers failures on superseded releases.
- `rejected` counts releases explicitly excluded by maintainers.

## `packages`

`packages` is an object keyed by package name.
The example keeps the main fields used for selection. The package, version and command examples use [one index snapshot](https://github.com/taffish/taffish-index/blob/c64f2014d256c5b85c9ad464350657b462a2d65d/index/packages/blast.json). Its `latest` is the recommendation at that point in time. Check your local index for the version selected today.

```json
{
  "blast": {
    "name": "blast",
    "latest": "2.17.0-r1",
    "repository_url": "https://github.com/taffish/blast",
    "command": {
      "name": "taf-blast"
    },
    "versions": {
      "2.17.0-r1": {
        "name": "blast",
        "version": "2.17.0",
        "release": 1,
        "version_id": "2.17.0-r1",
        "command": {"name": "taf-blast"}
      }
    }
  }
}
```

Package entry fields:

| Field | Type | Description |
| --- | --- | --- |
| `name` | string | Package name. |
| `latest` | string or null | Default for a query or install by package name. A non-null ID must exist in `versions`. A value of `null` means there is no recommendation. |
| `recent_version`, `recent_at` | optional, string or null | Most recently published accepted version and its publication time when known; not an installation recommendation. |
| `repository_url` | string | App GitHub repository. |
| `command.name` | string | Base command name. |
| `versions` | object | Mapping from version id to version record. |

<a id="select-release"></a>

## Select a release

`taf info` and regular indexed `taf install` (including `--dry-run`) look for a package name, a command name and a versioned launcher name, in that order.

| Query | Release selected |
| --- | --- |
| `taf info gget` | The package’s `latest`. If it is null, specify a version. |
| `taf info taf-gget` | Use `commands["taf-gget"].version` first. If absent or null, use the package’s `latest`. |
| `taf info gget 0.30.8` | The largest numeric `release` among records with exactly that `version` string. This includes indexed prereleases and works even when `latest` is null. |
| `taf info gget 0.30.8-r1` or `taf info taf-gget-v0.30.8-r1` | The exact ID. A conflicting ID supplied alongside a versioned launcher is an error. |

A version miss has no fallback. Full ID syntax takes precedence. For an upstream version literally named `1-r2`, specify `1-r2-r1` to select its first packaging revision. Upstream matching preserves case and a leading `v`. A full ID passed as a separate argument loses one leading lowercase `v` as a tag prefix. For an index key of `v1.0-r1`, pass `vv1.0-r1`.

If the second argument matches both an upstream version and an independent target, use separate queries or versioned launcher names. Include the packaging revision when specifying versions for dependencies, local lookups, repair, removal and MCP. A local command alias can point to a different installed version.

<a id="compact-query"></a>

## Compact queries and repeatable selections

Starting with 0.13.1, use `--compact` with `taf search` or `taf info` for a brief text view.
Add `--json` for the fields below. Omitting `--compact` preserves the existing JSON
structure. These views affect CLI output only. Index files still use `taffish.index/v1`.

```sh
taf search "quality control" --limit 3 --compact --json
taf info gget 0.30.8 --compact --json
```

| Query | Shape | Fields |
| --- | --- | --- |
| `search` | Array, or `[]` for no matches | `name`, `command`, `kind`, `version_id`, `summary`, `matched_fields` |
| `info` | Object for one target, array for several | `name`, `command`, `kind`, `version_id`, `summary`, `latest`, `selector`, `versions` |

The first query finds up to three Apps by task. `matched_fields` lists only matching
[`meta` fields](#meta). It can be empty for a name match. If the recommended record
is missing or its identity is inconsistent, search uses only package fields and
returns `null` for `version_id`. Both commands use `meta.summary`, falling back to
`meta.description` when blank. The summary is at most 160 characters including
the final `…` when truncated, or `null` if neither field has text. To inspect
the source commit, image or parameter help binding, use `taf info --json` without
`--compact` for the full record.

The second query selects one gget release. Suppose `versions` contains `0.30.9-r1`,
`0.30.8-r2` and `0.30.8-r1`, and `latest` is `0.30.9-r1`. The selected `version_id`
is `0.30.8-r2`. **Keep the original `version_id` in records and dependency declarations.
Pass `selector` to repeat a query or preview installation.** For example, run
`taf info gget 0.30.8-r2`.

Usually the two values match. When an ID starts with lowercase `v` or `-`, or looks
like a versioned launcher, `selector` adds a leading `v` to prevent ambiguity.
For example, `v1.0-r1` becomes `vv1.0-r1`, and `-2.4-r12` becomes `v-2.4-r12`.
For an MCP query by package name, pass this selector as `version` too.

<a id="interface-source"></a>

## Parameter help for one release

Once you have selected a release, read `packages[name].versions[version_id].interface` and the optional top-level `interface_source` **from the same snapshot**. Older clients can ignore these additions to `taffish.index/v1`. Help availability has no effect on software selection.

| Version field | What to read |
| --- | --- |
| `source: "bundled"` | The App repository at its own `source.commit`. Check `docs/interface.cwl` against the recorded byte count and SHA-256. |
| `source: "catalog"` | The ZIP at `path` in the **catalog** commit. Check its `bytes` and `sha256`, then both named members, `members["interface.cwl"]` and `members["review.json"]`, separately. |
| `null` | This index found no description at either source. |
| `{"status":"unknown"}` or `{"status":"conflict"}` | Unresolved or conflicting evidence. Neither is an instruction to fetch a different revision. |
| Field absent | Older record. Core may check the bundled file only. Absence is not a confirmed negative. |

`interface_source` specifies the fixed `repository` of `https://github.com/taffish/interface-catalog`, `schema_version: 2`, `profile: "help-v1"`, a 40-character `commit` and a `manifest` (`path`, `bytes`, `sha256`). The official index also records `ref`, `version` (null on main or the tag name for a tag) and `committed_at`. Resolve all paths at the full commit. The legacy `interface_catalog` pointer alone provides no v2 help. Keep the two formats separate.

Verify catalog help in this order.

1. Check the manifest `catalog.json` (up to 16 MiB). Match the canonical repository URL, App name, full version, command and **App release commit** exactly. Compare the binding’s `revision` with the entry’s `description_revision`.
2. Fetch only the selected ZIP (up to 8 MiB). A path such as `entries/bio/tools/agat/1.7.0-r1/rev-1/interface.zip` needs at least two classification directories between `entries/` and the App name. A single level gives a `location` error. Verify the ZIP’s original byte count and SHA-256 before extraction.
3. Expect exactly two regular files at the ZIP root, `interface.cwl` and `review.json`, each up to 32 MiB. Check each original byte count and lowercase hexadecimal SHA-256, then validate the English `help-v1` description, `ready` status, release identity and review.

If the manifest is temporarily unreachable, the client can still verify the archive on demand using a complete index binding. A known manifest digest mismatch or a conflicting entry blocks adoption of the affected description. The ZIP, description and review are immutable within a revision.

Both bindings identify a positive `revision`, independent of the packaging suffix. Match the repository, App, full release, command and App source commit. The [Index producer](https://github.com/taffish/taffish-index) selects the higher matching revision; a tie favors the bundle only when the CWL digests agree. Consumers verify that one selection. An archive digest is not a CWL digest. To compare the local and recommended copies, see [App interfaces](app-interfaces.en.md).

## Version Record

A version record describes a single release. This excerpt omits some metadata and per-backend test details. Installation requires `version`, `release` and `command.name`. For software selection, older records may omit `name` and `version_id`. When present, they must match their package and version keys. If `version_id` is absent, `taf info --json` fills it in from the selected key. It returns an object for one target or an array for several.

An explicit `interface` requires both `name` and `version_id`. For a `catalog` binding, `repository_url`, `command.name` and `source.commit` must also match the manifest. An older record with `"release": "1"` can pass software selection, but catalog verification requires a positive JSON integer, as in `"release": 1`.

```json
{
  "name": "blast",
  "kind": "tool",
  "version": "2.17.0",
  "release": 1,
  "version_id": "2.17.0-r1",
  "tag": "v2.17.0-r1",
  "interface": null,
  "license": "Apache-2.0",
  "repository_url": "https://github.com/taffish/blast",
  "repository_slug": "taffish/blast",
  "command": {
    "name": "taf-blast"
  },
  "runtime": {
    "pipe": true,
    "command_mode": true
  },
  "dependencies": {},
  "platform": {
    "os": [],
    "arch": [],
    "container": "optional",
    "min_cpus": null,
    "min_memory_mb": null
  },
  "meta": {
    "domain": "bio",
    "category": "sequence-search",
    "categories": ["sequence-search", "alignment", "genomics", "proteomics"]
  },
  "paths": {
    "main": "src/main.taf",
    "help": "docs/help.md",
    "dockerfile": "docker/Dockerfile"
  },
  "container": {
    "image": "ghcr.io/taffish/blast:2.17.0-r1",
    "dockerfile": "docker/Dockerfile",
    "image_tag": "2.17.0-r1",
    "image_tag_matches_version": true,
    "digest": "sha256:72ab8be4d4bf3944db9bd74b653a447f85948dff659fedffcaf4a49ac2687421",
    "platforms": ["linux/amd64", "linux/arm64"],
    "platform_digests": {
      "linux/amd64": "sha256:b9097231baa4dab367dbad7e9beb275f9266b5b5c6376c5afe88597b8492b2ee",
      "linux/arm64": "sha256:cc2d3c15e136e893dcbb339e467b15fc00803501d0e31cbcb145d48fb415f74f"
    }
  },
  "smoke": {
    "backend": "docker",
    "timeout": 120,
    "status": "passed",
    "checked_at": "2026-08-28T01:59:52Z",
    "backend_used": "docker",
    "policy_generation": "multibackend-1",
    "platform": "linux/amd64",
    "required_backends": ["docker"],
    "advisory_backends": ["podman", "apptainer"]
  },
  "trust": {
    "status": "passed",
    "checked_at": "2026-08-28T01:56:35Z",
    "policy": "taffish.index/trust-v2",
    "source": "taffish-index"
  },
  "source": {
    "repository": "taffish/blast",
    "ref": "v2.17.0-r1",
    "commit": "079c3933deb8f08433f057f8440bb2a8e038866d",
    "html_url": "https://github.com/taffish/blast/tree/v2.17.0-r1"
  }
}
```

Field descriptions:

| Field | Type | Description |
| --- | --- | --- |
| `name` | string | Package name. |
| `kind` | string | `tool` or `flow`. |
| `version` | string | App version. |
| `release` | positive integer, decimal string in older records | Packaging revision. |
| `version_id` | string | `<version>-r<release>`. |
| `tag` | string | Git tag, format `v<version>-r<release>`. |
| `license` | string/null | App wrapper license. |
| `repository_url` | string | App repository URL. |
| `repository_slug` | string | `owner/repo`. |
| `command.name` | string | Base command name. |
| `runtime.pipe` | boolean | Whether pipe mode is supported. |
| `runtime.command_mode` | boolean | Whether the app is command mode. |
| `dependencies` | object or null | Optional. See [Dependency Semantics](#dependency-semantics). |
| `interface` | object or null | Optional. See [Parameter help for one release](#interface-source). |
| `platform` | object | Platform constraints. |
| `meta` | object/null | Optional discovery metadata for search, filtering, and display. |
| `paths` | object | Project-relative paths. |
| `container` | object/null | Container metadata. |
| `smoke` | object/null | Smoke metadata and result for containerized apps. |
| `trust` | object/null | Hub/index trust-gate status. |
| `source` | object | App repository and revision. When `commit` is present, the installer verifies the actual Git commit and a clean working tree before building. |
| `upstream` | object | Optional upstream software source. |

## Meta

`meta` contains discovery metadata from `[meta]` in `taffish.toml` or from
index maintainer overrides. The Hub website uses it for search, categorization
and display. Installers treat it as optional. Local search in 0.13.0 ignores
these fields. Starting with 0.13.1, `taf search` also checks the six fields below
on the package’s recommended release. It skips missing or mistyped values
and matches only strings in arrays. Use [`taf info`](#select-release) for older releases.

Current fields:

| Field | Type | Description |
| --- | --- | --- |
| `domain` | string/null | Broad domain, such as `bioinformatics`. |
| `category` | string/null | Primary category token. |
| `categories` | array | Category tokens used for filtering and browsing. |
| `keywords` | array | Search keywords and aliases. |
| `summary` | string/null | One-sentence description. |
| `description` | string/null | Same human-facing description, kept for Hub compatibility. |

Since TAFFISH `0.8.1`, the compact app-side fields `category` and `summary`
are documented. `taffish-index` also accepts the richer Hub-side aliases
`categories` and `description`, then emits both forms so older and newer
consumers can read the same record.

## Metadata Overrides

Official index maintainers may supplement already published, immutable version
records through `metadata-overrides.toml`. Overrides are intended for display
and discovery metadata only: `meta` fields, plus upstream attribution fields
(`license`, `citation`, `doi`, and `pmid`) on records that already have an
upstream object.

Overrides do not change installable app identity: version ids, release tags,
source refs, container image tags, image digests, platform lists, smoke results,
and trust records still come from the app repository and index checks.

For new app releases, prefer writing `[meta]` and `[upstream]` directly in
`taffish.toml`. Use metadata overrides for historical records or index-side
metadata corrections that do not justify republishing the app.

## Container, Smoke, And Trust

`container` fields:

| Field | Type | Description |
| --- | --- | --- |
| `image` | string | Container image reference. |
| `dockerfile` | string/null | Project-relative Dockerfile path. |
| `image_tag` | string/null | Image tag parsed from `image`. |
| `image_tag_matches_version` | boolean | Whether the image tag matches `version_id`. |
| `digest` | string/null | Manifest-list digest recorded by the index builder. |
| `platforms` | array | Platforms reported for the image, such as `linux/amd64`. |
| `platform_digests` | object | Optional mapping from platform to per-platform digest. |

`smoke` fields:

| Field | Type | Description |
| --- | --- | --- |
| `backend` | string | Requested smoke backend: `docker`, `podman`, or `apptainer`. |
| `timeout` | number | Per smoke command timeout in seconds. |
| `exist` | array | Executables that should exist in the container `PATH`. |
| `test` | array | Commands that should exit with status `0`. |
| `status` | string/null | Usually `passed` for records in the main index. |
| `checked_at` | string/null | UTC smoke check time. |
| `backend_used` | string/null | Backend actually used by the index builder. |
| `policy_generation`, `platform` | string | Check policy version and tested platform. |
| `required_backends`, `advisory_backends` | array | Backends subject to required and advisory checks for this build. |
| `backend_results` | object | Per-backend evidence including status, check time, platform, source commit, image digest and smoke input digest. |

`trust.status` values currently used by the official index:

- `passed`: container digest/platform inspection and required smoke checks passed.
- `not_applicable`: non-container app version; no container smoke gate applies.

A required check failure blocks inclusion of a new release. Advisory failures are reported separately and allow inclusion. To check a particular backend and platform, read that backend’s entry in `backend_results`. The image’s `container.platforms` lists only the supported platforms. See the [Index policy](https://github.com/taffish/taffish-index) for the current gates.

## `commands`

`commands` maps each command to its package and recommended `version` (possibly `null`). An accepted, eligible GitHub Latest can be lower than another version number. A known prerelease is never recommended but may be installed by its exact accepted version ID. Do not infer a default from `recent_version`, from sorting `versions`, or from a local unversioned alias. For the full selection and fallback rules, see the [Index repository](https://github.com/taffish/taffish-index).

```json
{
  "taf-blast": {
    "package": "blast",
    "version": "2.17.0-r1"
  }
}
```

`taf info taf-blast` and `taf install taf-blast` use this mapping to find the
package. `taf search` searches package entries and their recommended version
records. A package can still be found by its package entry when its default
is null or the recommended record is unavailable.

## `repositories`

`repositories` maps GitHub repositories to packages.

```json
{
  "taffish/blast": {
    "repository": "taffish/blast",
    "packages": ["blast"]
  }
}
```

A repository usually contains one package, but the format allows one repository
to contain multiple packages.

## `warnings`

Non-fatal problems encountered during index generation are written to
`warnings`:

```json
[
  {
    "repository": "taffish/example",
    "ref": "v0.1.0-r1",
    "message": "missing docs/help.md"
  }
]
```

Warnings do not prevent other valid apps from being written into the index. The
web UI can display them, and maintainers should review them regularly.

## Build Reports

The index builder also writes reports:

```text
index/reports/latest.json
index/reports/<timestamp>.json
```

Report schema:

```json
{
  "schema_version": "taffish.index.report/v1",
  "generated_at": "2026-05-12T08:00:00Z",
  "organization": "taffish",
  "counts": {
    "failed": 1,
    "warnings": 0
  },
  "failed": [
    {
      "repository": "taffish/my-tool",
      "ref": "v0.1.0-r1",
      "version_id": "0.1.0-r1",
      "stage": "smoke",
      "message": "smoke command failed",
      "image": "ghcr.io/taffish/my-tool:0.1.0-r1"
    }
  ],
  "warnings": []
}
```

`taf update` and `taf install` use the main index. Consult the report separately
to diagnose exclusions or failed checks. Multi-backend reports include `policy`,
`advisory_failed` and its current and historical groups, and `rejected`.
`interfaces` summarizes help processing for the build. Use the release’s
`interface` field to check a specific version.

## Dependency Semantics

No dependencies:

```json
{
  "dependencies": {}
}
```

Single-version dependency:

```json
{
  "dependencies": {
    "taf-dep-tool": "0.1.0-r1"
  }
}
```

Multi-version dependency:

```json
{
  "dependencies": {
    "taf-x": ["0.1.0-r1", "0.1.0-r2"]
  }
}
```

Omitting `dependencies` or setting it to `null` or `{}` declares no dependencies.
An array of versions must be nonempty. Every entry is required. The installer
resolves dependencies recursively and checks for cycles.

For an individual target, `null`, `"latest"`, `"*"` and `""` request that
target’s default. If there is no recommendation, specify
a full version ID. Official Flows should pin full IDs including packaging
revisions.

## Upstream Omission Rules

If `taffish.toml` does not provide valid upstream fields, the version record
does not contain `upstream`. Index metadata overrides may supplement
upstream attribution fields only after such an upstream object already exists.

When upstream metadata exists:

```json
{
  "upstream": {
    "name": "CD-HIT",
    "type": "github",
    "url": "https://github.com/weizhongli/cdhit",
    "homepage": "https://github.com/weizhongli/cdhit",
    "repository": "weizhongli/cdhit",
    "version": "4.8.1",
    "license": "GPL-2.0",
    "doi": "10.1093/bioinformatics/bts565",
    "pmid": "23060610"
  }
}
```

Consumers should not assume that `upstream` always exists.

## Compatibility Principles

Index JSON consumers should:

- check `schema_version`
- tolerate new index fields while strictly checking allowed fields in catalog sources and release bindings
- tolerate missing optional fields
- treat `meta` as optional discovery metadata
- read `category`/`summary` and `categories`/`description` compatibly
- not display missing `upstream` as "no source"
- not interpret dependency arrays as alternatives
- use `source.ref` and `source.commit` to track app source
- use `upstream` to track the wrapped software source
- treat missing `smoke` or `trust` as unknown/legacy metadata, not as proof of failure
- read reports separately from the main installable index
