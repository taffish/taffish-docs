# App parameters, use cases and interfaces

[English](app-interfaces.en.md) | [中文](../zh/app-interfaces.cn.md)

Choose the **exact release** you use. The [Hub](https://taffish.github.io/en/) shows public help; `taf which` inspects the local installation. The interface commands here target TAFFISH 0.13.2. Start with [installation](quick-start.en.md#install). Previous guides: [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/app-interfaces.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/app-interfaces.en.md).

## From an option to a command

1. Search for `scanpy` on the Hub and open [1.13.1-r1](https://taffish.github.io/en/apps/scanpy/1.13.1-r1/). Browse common uses by task, or search commands and parameters for an option.
2. Check the entry point, inputs and conditions before reading the examples, outputs and possible file changes. The entry point determines the command; one command can have several uses. Examples are not defaults.
3. Try the generator. Check switches, required inputs, exclusive options and quoting. Substitute your paths and check stdin, redirection and existing outputs. Extra combinations or manual edits can change the expected results. The browser drafts a command; it does not read local inputs or run the tool.
4. Compare with `taf which scanpy 1.13.1-r1 --json` before copying. If the version or description digest differs, decide which one you need to reproduce. Start a record from the [release guide](https://taffish.github.io/ai/scanpy/1.13.1-r1/reproduce.md).

For example, to list available datasets, confirm that release is installed and preview the wrapper:

```sh
taf-scanpy-v1.13.1-r1 --compile scanpy-prepare-datasets --list-datasets
```

Put `--compile` immediately after the launcher name. Adding `--` before it selects execution. Check the generated shell for the program name and option. To check the combination, use [typed MCP planning](taffish-mcp.en.md#app-values) with the boolean `true` for `listDatasets`. A preview does not run the tool. See [wrapper arguments](taf-script-tutorial.en.md#wrapper-calls) when moving a call to a Flow or MCP.

## Three different versions

| Example | What it identifies |
| --- | --- |
| `1.2.3` | Upstream software version. |
| `1.2.3-r2` | Its second TAFFISH packaging revision, including entry points and runtime settings. |
| `rev-3` | Third description revision for that exact App release. A correction need not rebuild the App. |

`docs/interface.cwl` is an English `help-v1` description. It records entry points, typed parameters, bindings, rules, representative uses and side effects for one release. Even a `ready` description can declare partial coverage. Original command help still matters. A description revision neither selects the software nor changes the launcher.

<a id="pin-release"></a>

## Select the software, then check the help source

Suppose your notes identify only the upstream gget version `0.30.8`. To check its help, first [resolve the packaging revision](quick-start.en.md#pin) in the current Index. These queries use the personal scope. For a system installation add `--system` to each query.

```sh
taf info gget 0.30.8 --compact --json
```

If r1 and r2 are the only revisions indexed for this upstream version, `version_id` will be `0.30.8-r2` even when the recommendation in `latest` is `0.30.9-r1`. This selection cannot tell you which revision ran in the original analysis. Prefer the versioned command from the original record when available.

Keep the original `version_id` in your analysis record. Since 0.13.1, use the `selector` from the [compact result](index-json-spec.en.md#compact-query) to look up that release again or as the MCP `version`. Here it is `0.30.8-r2`. For ID `v1.2.3-r1` the selector is `vv1.2.3-r1` because the first lowercase `v` is treated as a tag prefix. **Omit `--compact` to see the full [Index binding](index-json-spec.en.md#interface-source).**

```sh
taf info gget 0.30.8-r2 --json
```

If you see `"interface": null`, this Index has no structured help recommendation for that release. On 0.13.0, start with the full record. The examples below illustrate three cases. Recommendations can change as the Index is updated.

- [gget 0.30.9-r1](https://taffish.github.io/ai/gget/index.json): `bundled` verifies the description in the App release commit.
- [AGAT 1.7.0-r1](https://taffish.github.io/ai/agat/index.json): `catalog` retrieves only that revision’s `interface.zip` at the pinned commit and checks the description and review. The binding applies even when the App bundles an older copy.
- [FastQC 0.12.1-r1](https://taffish.github.io/ai/fastqc/index.json): if the release lacks structured help, you can still install it and read `taf-fastqc-v0.12.1-r1 --help`. Another version's options are not evidence for this release.

## Inspect and update help separately

This example assumes you have run `taf update` and have AGAT 1.7.0-r1 installed in the same scope. This also works for Apps you kept when upgrading from 0.12.0. If you need to install AGAT, preview with `taf install --dry-run agat 1.7.0-r1`. Remove `--dry-run` if you decide to install the App and its dependencies. Installation may download the selected description.

```sh
taf info agat 1.7.0-r1 --json
taf which agat 1.7.0-r1 --json
taf outdated --json
taf upgrade --interfaces agat 1.7.0-r1
```

- `info` reports the recommendation for this release. Check `interface.source` and `interface.revision`. For the CWL digest, use `interface.sha256` for bundled help or `interface.members["interface.cwl"].sha256` for catalog help. In the latter case `interface.sha256` identifies the ZIP.
- `which` reads only the local installation. Check `interface.status` and `interface.reason`. For `ready` help, compare `interface.revision` and `interface.sha256` with the recommended revision and CWL digest for that same App release. The separate `interface.provenance_sha256` identifies the source record.
- In `outdated`, `items` covers software. Find the row in `interfaces` by `name` and `version_id` to compare `active` and `recommended`. For catalog help, `cached` reports whether the ZIP is in the cache and `requires_fetch` tells you whether an update needs to retrieve it. Even when software is `current`, an older installed release may have a new description.
- The last command is an offline preview. You can also write it as `taf upgrade --interfaces taf-agat-v1.7.0-r1`. To apply an available change, run `taf upgrade --interfaces agat 1.7.0-r1 --yes`, then repeat `which`. The software version, launchers and dependencies stay the same.

To include all installed releases, even historical ones, run `taf upgrade --interfaces --all-installed --json`. Find the entry by `package_name` and `version_id` in the `items` array of `taffish.interface-upgrade/v1`, then check `status` and `reason`. The `interfaces` array in `taf outdated --json` uses `name` for the package. A preview reports `would-update` for a proposed change and `current` if no change is needed. Add `--yes` after reviewing the plan to allow retrieval and activation. Look for `updated` and `skipped` in the result. Any `failed` item gives the command exit status 1. Successful updates stand.

`taf update` refreshes the Index and tries to verify the manifest, leaving active help in place. Repeating a normal install leaves it in place too. By default, `taf upgrade` previews software upgrades. Use [repair](troubleshooting.en.md) for a damaged installation.

## Offline use and troubleshooting

Active descriptions remain readable offline, including through [local MCP](taffish-mcp.en.md). Images, dependencies and data are separate. A private `--from` installation uses only its own bundled file. For a local mirror, keep the matching Index and `interface-catalog/<commit>/` tree together. A custom HTTP index is not automatically a trusted catalog source.

- If FastQC 0.12.1-r1 is installed and its index record explicitly says `"interface": null`, `taf upgrade --interfaces fastqc 0.12.1-r1` reports `missing` and exits 1. The batch preview skips this entry. The App remains usable.
- If the index was saved but the manifest is temporarily unreachable, the CLI warns you. A complete index binding can still verify the selected ZIP on demand. A manifest digest mismatch or conflicting entry blocks adoption of the affected description. Check the source and repeat `taf update`.
- Missing or rejected help leaves a successful App installation and any verified active description in place. Updates reject downgrades and changes to the text under the same revision.
- If 0.13.0 flags a valid description containing decimal values, as seen with some BEDTools or BEDOPS releases, recheck with `taf which` and `taf doctor` on 0.13.1 or later before deciding whether to repair the installation.
- If `taf which` reports an invalid installation record, check the receipt. For `inspection-failed`, check scope, paths and read permissions before retrying. Only a completed inspection can establish that a release is absent from that scope.
- To report an issue, include the full release, entry point, revision, digest, a shareable minimal example and the expected and observed behavior. Tell [Hub maintainers](https://github.com/taffish/taffish.github.io/issues) whether the problem is in the display or the source text. Remove private paths, credentials and data.

[Back to documentation](../README.md)
