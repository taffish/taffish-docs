# TAFFISH MCP Guide

[English](taffish-mcp.en.md) | [中文](../zh/taffish-mcp.cn.md)

> “Check my installed Scanpy 1.13.1-r1. Which option lists the available datasets? Preview the call and stop before running it.”

One `readonly` connection to `taffish-mcp`, the local stdio server bundled with TAFFISH, is enough to answer this question. This guide covers **TAFFISH 0.13.2**. Check the server your client actually uses. Previous guides: [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/taffish-mcp.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/taffish-mcp.en.md).

## Table Of Contents

- [When to use it](#when-to-use-it) · [Installation and verification](#installation-and-verification) · [Client configuration](#mcp-client-configuration)
- [Modes and tools](#current-tool-surface) · [Offline reference](#resources) · [Prompts](#prompts)
- [Discover Apps](#find-apps) · [Typed inputs](#app-values) · [Wrapper arguments](#wrapper-preview) · [Read a long preview and correct a draft](#shell-pages)
- [Look up usage and preview a call](#typical-workflows) · [Execution and approval](#safety-model) · [Troubleshooting](#troubleshooting) · [Current boundaries](#current-boundaries)

## When to use it

For public information, start with the [Hub](taffish-hub.en.md) or the [bundled Skill](agent-skill.en.md). Neither requires MCP registration. Use local MCP to let an assistant check an installation, explain an option combination or inspect a script in your workspace. For terminal use, see the [App interface guide](app-interfaces.en.md).

## Installation and verification

Follow the [quick start](quick-start.en.md#install), then check the machine where the client runs:

```sh
command -v taffish-mcp
taf --version
taffish --version
taffish-mcp --version
```

Finding the executable in a terminal tells you nothing about the client connection. The installer leaves client MCP settings unchanged.

## MCP client configuration

For clients using `mcpServers`, replace the absolute path below with a trusted executable. No arguments are needed. Have the client launch the service from the intended project directory. Save and reconnect.

```json
{
  "mcpServers": {
    "taffish": {
      "command": "/absolute/path/to/taffish-mcp",
      "args": [],
      "env": {"TAFFISH_MCP_MODE": "readonly"}
    }
  }
}
```

<a id="client-specific-setup"></a>

### Verify the actual connection

See [client setup](mcp-clients.en.md). After connecting, upgrading or rolling back, call `taffish_get_version` and inspect `tools/list` **through that client**. Select tools by service and name together. A process launched by the Skill may differ from a registered service.

- Check `mode`, `management_enabled`, `execution_enabled` and the tools listed. For read-only access, require `readonly`, both flags set to `false` and a matching tool list. `execution_enabled=false` alone also occurs in `classic`. Older versions that omit the mode cannot confirm a read-only connection.
- Check the workspace, scope, user and system roots and any overrides in `connection`. To investigate a mismatch, pass `{"includeIdentity":true}` and compare the executable path, startup and disk digests and installation receipt in `identity`. A `null` value means unknown. Matching files do not authenticate a publisher.

<a id="current-tool-surface"></a>

## Choose a mode before choosing a tool

`TAFFISH_MCP_MODE` selects the mode at startup. The default when unset is `classic`. Unrecognized values fall back to `readonly`. An assistant must never switch modes to gain permissions.

| Mode | Available actions |
| --- | --- |
| `readonly` | Query, validate, compile and preview. No management writes or execution. |
| `classic` | Also update the Index, manage installations and create or build projects with permission. Execution is off. |
| `execute` | No management writes. A configured runner allows review requests for eligible plans, approved launches and receipt queries. |

Use `taffish_plan_install` or `taffish_plan_uninstall` for previews in any mode. Supply one `target` or a nonempty `targets` array. Use `version` only with a single target. **Omit `dryRun`** because even `true` is rejected here. In each installation preview, check `path_effects` and `dependency_preview` for replacements and unresolved direct dependencies. A later failure in an actual batch leaves earlier changes in place.

Ask before reading personal history, which may include runs of shared Apps. `resources/list` only lists resources. Calling `resources/read` on `taffish://history` returns the 20 most recent entries. For `taffish_list_history`, omit `scope` or use `"scope":"user"`. Both `"scope":"system"` and `systemHome` are rejected. Never substitute a personal lookup for a system request.

Only `classic` offers these five management tools. Obtain permission before making changes.

- `taffish_install_app` and `taffish_uninstall_app` default to `dryRun: true`. The boolean `false` applies changes. Installation may download dependencies and a description archive. Check each result's `installed_p` and `interface` separately.
- `taffish_update_index` refreshes the Index and records its origin by default. Set `syncInterfaceCatalog: true` to also attempt to verify and cache `catalog.json`. Check `interface_catalog.status` separately: the manifest sync can report `failed` even after the Index was saved. Neither option downloads description ZIPs or replaces active descriptions.
- `taffish_create_project` creates files. `taffish_build_project` can write a launcher and snapshot. Since 0.13.2, a Flow build leaves `taffish.toml` untouched if the dependencies match. Otherwise even a cached build can rewrite `[dependencies]`, removing stale entries and comments in that section.

### If the software is current, is the help current too?

In any mode, call `taffish_check_outdated` with `{"target":"scanpy","scope":"user"}`. It reads local records only. Even when the software status in `items` is `current`, an installed release can still have an `outdated` description.

Find the release in `interfaces` by `name` and `version_id`. Check `status` and `reason`, then compare the `active` description with the one `recommended` by the Index. For a Catalog recommendation, `cached` tells you whether the ZIP is already on disk and `requires_fetch` whether an update needs to download it. A cached ZIP does not imply activation.

Only the CLI can update a description on its own or repair an installation. Preview in the original installation scope, adding `--system` for a system installation. Use the package name and a full version selector including `-rN`. If `version_id` in the [compact result](app-interfaces.en.md#pin-release) matches the installed release, copy `selector` into `SELECTOR` below.

- **Update only the description:** `taf upgrade --interfaces APP SELECTOR --dry-run`. After checking the recommendation and obtaining permission, replace `--dry-run` with `--yes`.
- **Repair a damaged installation:** `taf install APP SELECTOR --repair --dry-run`. Remove `--dry-run` only with separate authorization. Never substitute a forced install or uninstall through MCP for repair.

<a id="resources"></a>

## Look up language and project rules offline

Use `resources/list` for discovery. Read `taffish://docs/reference` or call `taffish_get_help` with `{"topic":"reference"}` for the embedded English table of contents. No source checkout is needed. The JSON below shows **tool arguments**, not shell commands.

Copy section names from the running server’s reference. If the section below is missing from your build, omit `section` and page through the topic.

For example, to check a required positional argument such as `::$1::`, pass this to `taffish_get_help`:

```json
{"topic":"arguments","section":"Required Positional Arguments","limit":256}
```

`taffish_get_help` counts `offset`, `limit` and `nextOffset` in characters. Keep the same topic and section. Pass each `nextOffset` as `offset` until it returns `null`. For a short pipeline example use `topic=flow` and `section=Quick start`. Other topics include `language`, `project-spec`, `shell` and `containers`.

Source and file compiler tools accept up to 1 MiB of UTF-8 source text per call. App and project inspection and usage summaries accept `helpMaxBytes`. Only `taffish_inspect_project` also accepts `releaseMaxBytes`. Both limits count UTF-8 bytes and default to 262144 each. Pass a nonnegative JSON integer. Zero returns empty text.

Read `taffish://mcp/tools` for schemas and `taffish://mcp/safety` for permissions. `taffish://installed`, `taffish://index/summary` and `taffish://project/current/summary` cover local installations, the Index and the current project. They may contain private details.

## Prompts

Use `prompts/list` to discover templates and `prompts/get` to retrieve one. Try `inspect-taffish-app` for an App, `explain-taf-source` for source or `debug-taffish-project` for troubleshooting. `prepare-taffish-publish` guides prepublication checks only. Prompts grant no write or execution permissions.

<a id="find-apps"></a>

## Find an App by task

If you know the task, such as quality control, search the local Index. If you already know the release, look it up directly. Check each tool’s input schema in `tools/list` first. Older servers can ignore unknown fields. If `compact` is unavailable, omit it and narrow the query.

Pass these tool arguments to `taffish_search_apps`.

```json
{"query":"quality control","scope":"user","compact":true,"limit":3}
```

- Compare purposes and versions in `matches`. Each `matched_fields` array names matching metadata fields. To check exact keyword membership, inspect `meta.keywords` with `taffish_get_app_info`. If absent, omit `compact` and check `record.meta.keywords`.
- Compact search defaults to five rows per page. This example asks for three. Keep the query, scope and page size fixed. Pass `nextOffset` as `offset` until you find the target or receive `null`. Restart after an Index refresh. Compact `taffish_list_apps` pages also count records, returned in `items`. Use `mode=online` for the local Index or `mode=local` for installations.
- For a known release, pass `{"target":"gget","version":"0.30.8-r2","compact":true}` to `taffish_get_app_info`. Compare the selected `version_id` with the recommended `latest`. If you only know the upstream version, [resolve the release in the CLI](app-interfaces.en.md#pin-release) and pass `selector` as the MCP `version`. Check installation separately with `taffish_locate_app` in the same scope.

A search hit cannot confirm an option. For an empty result, first check whether the Index is readable, then try a more specific term or synonym.

<a id="typical-workflows"></a>

## From local help to a call preview

### 1. Identify the installed version

Pass the following to both `taffish_locate_app` and `taffish_get_app_interface`:

```json
{"target":"scanpy","version":"1.13.1-r1","scope":"user"}
```

The first locates the installation. The second reads its active `help-v1` description offline, even without writable temporary storage. Check `version_id` and `app.version`. Query `scope: "system"` separately for shared installations, even if the service itself comes from a shared directory. In the full `taffish_get_app_info` result, `record.interface` is the local Index recommendation. It cannot confirm installation or activation. Before attributing a commit to a local App, check `trust.origin_kind` and `trust.source_commit_verified` in `taffish_inspect_app`.

Keep the packaging revision (`-rN`). Alternatively, use the returned `artifact_name` as `target` and omit `version`. The selector strips one leading lowercase `v` as a tag prefix but preserves uppercase `V`. For ID `v1.2.3-r1` send `vv1.2.3-r1`. Sending `v1.2.3-r1` selects `1.2.3-r1`.

### 2. Find an entry and a parameter

Continue with `taffish_get_app_interface`. Keep `target`, scope and version, and pass back `interfaceSha256` and `provenanceSha256` to pin the description and its source evidence. This lookup tool rejects a field named `appRef`.

1. When available, use `"compact":true` to find entries, parameter IDs and scenario keys. Confirm `profile` is `help-v1`. Compare the full App release in `app.version` and the description revision in `revision` separately. If `explicitEntryRequired=true`, select an entry explicitly. Only a declared `#main` can be the default. Choose `entry` from `entries[].id`. If this release returns `#datasets`, select it to list scenarios and parameters. Pass each key in full even when it exceeds 512 characters.
2. Copy `scenarios[].key` and `parameters[].id`. A compact parameter page retains the definition and `defaultLexemes` but may omit full rules and risks. Before planning, omit `compact` and check the full scenario with `"entry":"#datasets"`, `"scenario":"list"` and `"parameter":"listDatasets"`. A parameter-only lookup omits the scenario. Check types, defaults and rules to determine required inputs. `common` highlights frequent inputs.
3. If the client truncates a response and the tool supports `pageBytes`, try 2048 and restart. This bounds an encoded page or fragment. The protocol adds overhead. To continue, keep the original selectors, `compact`, `pageBytes` and digests on the same connection. Leave omitted options out. Pass `nextOffset` and `nextCursor` as `offset` and `cursor` until `nextCursor=null`.
4. With a `fragment`, the cursor can advance even when the offset stays fixed. Join the fragments of that page in order and verify `frameSha256` over its UTF-8 bytes before parsing. Drop `queryId`, `cursor` and `offset` after changing the selection or page size or when a cursor expires. If a digest changes, check the source again and replan.

<a id="app-values"></a>

### 3. Preview the combination

If your installation returned that entry and scenario, replace both digest placeholders with values from **the same local lookup**. Confirm `appRef` and `scope` before passing this to `taffish_plan_invocation`:

```json
{
  "kind": "app",
  "appRef": "taf-scanpy-v1.13.1-r1",
  "scope": "user",
  "interfaceSha256": "<interfaceSha256>",
  "provenanceSha256": "<provenanceSha256>",
  "entry": "#datasets",
  "scenario": "list",
  "values": {"listDatasets": true}
}
```

Use parameter IDs (`listDatasets`), not CLI flags (`--list-datasets`), as keys in `values`. Send the original values without shell quoting or an `args` field. Keep `0`, `false` and `""` in their original types. Omit unspecified inputs. A CWL default applies to an omitted key and to an explicit `null`, but only the latter counts as `supplied`. Examples are not defaults.

When another scenario needs a path, check its **declared type**. Each example below is the value of one key in `values`. Substitute the actual path.

| Declared type | JSON value |
| --- | --- |
| `File` | `{"class":"File","path":"example.nwk"}` |
| `Directory` | `{"class":"Directory","path":"example-dir"}` |
| `string` | `"example.nwk"` |

`File` and `Directory` reject plain strings (diagnostic code `invalid`). Supplying `class` alone leaves the path unmapped (`needs_resource`). Provide `path` rather than copying a `resourceHint` from the help.

Read the outer `status` and `executionEligible` in `structuredContent` first. Since 0.13.2 the App plan text shows these first too. Clients should still read the complete object by key. A valid preview may omit `ok`, and `isError=false` can accompany invalid input.

- If binding fails, read the specific `field`, `message` and applicable `rule` in the outer `diagnostics` before the generic `not_ready`. Array indexes start at zero. For `needs_input`, check for missing inputs. Correct types or supply missing resources as indicated and replan.
- If `binding` is present, check `binding.diagnostics` and `binding.assessment.effects`. Otherwise look for `assessment.effects` on the outer result. Missing fields leave risks such as overwriting files unresolved.
- For this example expect `argv` to be `["taf-scanpy-v1.13.1-r1","scanpy-prepare-datasets","--list-datasets"]` with `executed=false`. The first word of `binding.argv` is the description's `taf-scanpy`. Never join `argv` with spaces to make a shell command.
- `binding.status=ready` means only that binding succeeded. On a read-only connection the outer result still says `status=preview_only` and `executionEligible=false`. Check `restriction` for the reason. Supplying `context`, even `{}`, also limits the call to a preview. Only `executionEligible=true` allows a [request for independent review](#safety-model).

<a id="wrapper-preview"></a>

### 4. Check a wrapper, script or Flow separately

Wrapper previews require a matching local Index record and installed source. Pass this to `taffish_compile_app_invocation`:

```json
{"target":"scanpy","version":"1.13.1-r1","scope":"user","args":["scanpy-prepare-datasets","--list-datasets"]}
```

`args` is the string array left after the calling shell and launcher process the command. Omit the launcher name and the `--` or `--compile` it consumes. Keep the program, subcommand, the tool’s own `--` and any literal characters needed by the next shell. For the [example wrapper that joins arguments into shell text](taf-script-tutorial.en.md#wrapper-calls), the title is `"A (B)"` in `values` but `"'A (B)'"` in `args`. Do not add those single quotes when forwarding individual arguments directly.

- For `compiled=true` inspect `shell`. For `compiled=false` inspect `error`. Both return `executed=false` and `app_option_validity=unknown`. Compilation cannot validate upstream options or override a failed plan.
- Since 0.13.2, `structuredContent.args` is an array on compilation success or failure. Omitting `args` or sending `[]` returns `[]` (formerly `false`). `[""]` contains one empty string. Check the array length. Earlier failures, such as an installation lookup error, can omit the field.

**Scripts and Flows**

- Check a draft with `taffish_validate_source` or preview it with `taffish_compile_source`. See the [repair example](agent-skill.en.md#check-draft) and [TAF tutorial](taf-script-tutorial.en.md).
- In `taffish_inspect_project`, confirm `project.ok` before treating `paths.main_file` as the entry. If the check fails, inspect `[package].main` in `taffish.toml`. The resource `taffish://project/current/src/main.taf` always refers to that literal path.
- For a saved script or project, use `taffish_plan_invocation` with `kind: "file"` and `path`, or `kind: "project"` and `startDir`. `args` is a string array. Declare files in `inputs` and `outputs`. Set `stdin` to an input file or omit it for EOF. Protocol input is never passed through.

<a id="shell-pages"></a>

#### Check the generated shell page by page

Check that `taffish_compile_source` advertises paging, then pass these arguments. This example deliberately limits pages to eight characters to demonstrate paging. For a short preview, omit `limit` and `offset` to read `shell` directly.

```json
{"source":"<shell>\ncat \"::$1::\"\n","args":["demo reads.txt"],"limit":8}
```

1. Check both `isError` and `structuredContent.ok`. Changing `args` to `[]` should produce a missing `$1` error. Restore the argument and try again. For syntax errors, look for `error.line`, `error.column`, `error.message` and any `error.hint`.
2. Each call recompiles the input. Keep the source, arguments and page size fixed. Send back `shellSha256` and pass `nextOffset` as the next `offset` in characters, stopping at `null`. Use the same procedure with `path` for `taffish_compile_file`.
3. Join `shellPart` values in order. Check the full UTF-8 byte count against `bytes` and the SHA-256 digest against `shellSha256`. If the preview changes, discard all parts and start again. Look for `cat "demo reads.txt"` in the complete preview. Removing the double quotes from the source may still compile, but the shell would split the filename. Never execute the fragments or the combined preview.

**Trace a Flow without running it.**

1. Pass `path` to `taffish_summarize_file` or `source` to `taffish_summarize_source`. Read `flow.issues`, then each step’s `streams` and ordered `redirects`. In `a | b < file`, `b` reads the file. For `shell=partial` or `streams=null`, check the compiled shell before inferring where data goes.
2. Repeat with `step: 1` for the first inline call in source order. Check `flow.child.status` and the selected version before passing `flow.child.help_query` to `taffish_get_app_interface`. In `classic`, a `userHome` or `systemHome` override applies to that summary alone. Follow up on a server configured for the same installation root.
3. For a declared slot, query the parent entry, scenario, digests and `slot`. If `slotResolution.helpResolved` is true, send `slotResolution.helpQuery` unchanged for child help. Add the returned `trail`, child scenario and slot name only when looking up another slot. Parent previews and child help leave actual forwarding and data flow unverified.

<a id="safety-model"></a>

## When to request a run

Stop here for a usage question. If execution is necessary, read the [security model](security-model.en.md) and [client setup](mcp-clients.en.md). Stay read-only if the assistant or another connection could change approval records, trusted programs or policy, or run arbitrary commands under the same account. Independent approval cannot be guaranteed in that situation.

A trusted operator configures a separate `execute` connection:

- Set `TAFFISH_MCP_RUNNER` to the absolute path of the same trusted executable that launches the service. The last path component must be `taffish-mcp` or begin with `taffish-mcp-`. This applies to the link name when using a symlink. A separate copy fails even with identical bytes.
- Set `TAFFISH_MCP_ENGINE` to an absolute path to the local engine. The filename must be `docker` or, on Linux only, `podman`. Check the engine with `taffish_check_execution` even if `execution_enabled=true`.
- Set `TAFFISH_MCP_STATE` to the canonical absolute path of an existing directory owned by the server account with permissions exactly `0700`. The state directory and workspace must be distinct, and neither may contain the other.
- Use a local Unix socket for Docker. Leave `DOCKER_HOST`, `DOCKER_CONTEXT`, `CONTAINER_HOST` and `CONTAINER_CONNECTION` unset or empty in the server environment.
- Set either `TAFFISH_MCP_IMAGE` to one approved full local image ID or `TAFFISH_MCP_IMAGES` to a comma-separated list of 1–64 distinct IDs. Undeclared images require the single fixed ID. The image must provide `/bin/sh`, `ln`, `wc` and `cat` and have no implicit volumes. A declared image also needs an empty or unset `Config.Entrypoint`.

Each run uses one image without network access, image pulls or host project or home mounts. Inputs are read-only copies of regular files with a single hard link. Directory trees, nested containers and Apptainer execution are unsupported.

Use filenames such as `reads.fastq` for inputs and outputs, without directories such as `data/`. Each name must be 1–128 characters long and start with an ASCII letter, digit or underscore. Subsequent characters may also include spaces, periods, plus signs and hyphens. Inputs and outputs together must fit within `maxFiles` and have distinct names ignoring case. If supplied, `stdin` must match a declared input name exactly, including case.

For Apps, only `help-v1` entries with `dispatch=program` can reach review. `host` and `flow` entries are preview-only. By default the runner also requires an installed tool with a known source commit and a single matching declared image. Files, local projects, program entries in installed Flow packages and Apps without a source commit or declared image also require `TAFFISH_MCP_ALLOW_CODE=1` at trusted startup. This does not bypass dispatch restrictions, other checks or approval.

### From review request to receipt

1. On the `execute` connection call `taffish_check_execution` with `{}`. `disabled` means no execution interface. For `blocked` see `issues[].next`. `checked` covers preliminary checks only. `needs_plan` defers image verification to a specific plan. Recheck the installation and description, then replan **on this connection**. `resources` can only lower the default limits or those set by `TAFFISH_MCP_LIMITS`.
2. Proceed only with `executionEligible=true`. Pass `planId` to `taffish_get_plan_summary` to check the frozen version, arguments, input digests, image, outputs, limits and expiry. Send the original `planId` and `requestKey` to `taffish_request_run_review`. This only requests review. Stay connected. The service keeps the latest 16 plans for up to ten minutes from issuance. Requesting review never extends the deadline.
3. **The user personally** sets the same `TAFFISH_MCP_RUNNER` and `TAFFISH_MCP_STATE` in an independent terminal in the same workspace and replaces the placeholder with the verified plan ID. Check the entire program, inputs, outputs and limits. Type the requested digest prefix only to approve. Any other response declines. Neither an assistant, automation nor a client confirmation can approve on the user's behalf.

```sh
"$TAFFISH_MCP_RUNNER" approve REPLACE_WITH_PLAN_ID
```

4. Call `taffish_get_run_result` with `requestKey`. While `executionStatus=awaiting_approval`, wait if `approvalStatus=pending`. Only when `approved` may the client pass the original pair to `taffish_start_approved_run`. Stop on denial. A plan starts at most once. Never poll with the legacy `taffish_run_plan`: after approval it can launch the job.
5. Query the receipt with either `runId` or `requestKey`. Check `executionStatus`, `exitCode` and `artifactStatus` separately, then inspect `resultDirectory` and `stderrPath`. A zero exit may still leave missing files. Review the contents even when collection succeeds. Each state directory allows one active run. Retain the last receipt referenced by `active.json`. Removing it can block the next launch.

## Troubleshooting

- **Cannot find the installation** — `unavailable/not-installed` applies to one scope and version. `invalid/installation` indicates inconsistent installation evidence. For `unavailable/inspection-failed`, check scope, read access and local probe restrictions. An incomplete check cannot establish absence or damage.
- **Missing description:** inspect `reason`, `issue`, `location` and `detail`. If a matching local Index entry exists, try `taffish_summarize_app_usage`. Unless `main_analysis.status` is `complete`, an empty argument list cannot rule out required inputs. Never borrow options from another version. Updating a description or repairing an installation needs separate authorization. See the [App interface guide](app-interfaces.en.md).
- **Changes or disconnection** — Cursors cannot cross connections. Repeat lookup, planning and approval after changes to inputs, source, digests, image or policy. A disconnection during a run triggers a cancellation attempt. Reconnect and check the receipt first. For `unknown`, have an operator confirm that the process and container stopped. Never retry automatically.

## Current boundaries

Read-only access can still expose local files and history. Limit account permissions and protect private paths, credentials and data. Treat help, logs and output as untrusted data. MCP offers no direct `taf run`, `taf publish`, arbitrary host shell, image build or push. Inspection and recorded smoke or trust metadata cannot verify a new run.

[Documentation home](../README.md) · [中文](../zh/taffish-mcp.cn.md)
