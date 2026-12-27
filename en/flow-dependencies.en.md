# Flow And Dependencies Guide

[English](flow-dependencies.en.md) | [中文](../zh/flow-dependencies.cn.md)

A Flow’s `[[taf: ...]]` call names the command used at a step. Its `[dependencies]` section tells the installer which release to prepare. This guide shows how to check both with TAFFISH 0.13.2. For output, reporting and release conventions, see the [Flow developer guide](taf-flow-developer-guide.en.md). For nested steps see [backend precedence](container-apps.en.md#backend-selection).

## Table Of Contents

- [Role Of A Flow](#role-of-a-flow)
- [Basic Form](#basic-form)
- [`[[taf: ...]]`](#taf-)
- [`@:` Parameter Blocks](#-parameter-blocks)
- [Dependency Declaration](#dependency-declaration)
- [Multiple Versions](#multiple-versions)
- [Dependency Sync](#dependency-sync)
- [Install Behavior](#install-behavior)
- [Inspect steps with MCP](#inspect-steps-with-mcp)
- [Design Advice](#design-advice)
- [Common Mistakes](#common-mistakes)

## Role Of A Flow

Tool apps wrap individual upstream tools. Flow apps compose multiple tool apps or flow apps into a workflow.

Flow apps are suitable for:

- QC workflows.
- Alignment workflows.
- Assembly workflows.
- Annotation workflows.
- Multi-step bioinformatics pipelines.

Flow apps are not ideal for:

- Wrapping one upstream tool.
- Hiding a large pile of hard-to-maintain shell logic.
- Implicitly depending on undeclared external commands.

## Basic Form

This fictional counter from the Core examples demonstrates static checking and compilation. You do not need to install or run the child App. Start in an empty practice directory:

```sh
taf new counter-flow --flow --version 0.1.0
cd counter-flow
```

In `counter-flow`, replace `src/main.taf` with:

```taf
ARGS
<(@:)count>
RUN
<taffish>
[[taf: taf-contract-demo-v0.1.0-r1 --count 3 ::(@:)count:: ]]
```

Append this section to `taffish.toml`. If the section already exists, merge the entry instead of duplicating the section:

```toml
[dependencies]
taf-contract-demo = "0.1.0-r1"
```

Run these commands in the project root. The last two print shell text without passing it to a shell for execution:

```sh
taf check
taffish src/main.taf
taffish src/main.taf @count: --quiet @:
```

Compare the output. Look for `taf-contract-demo-v0.1.0-r1 --compile --count 3` in the first compilation. The second adds `--quiet` after `3`. The parent supplies the fixed count. The optional block adds words only when provided. This exercise does not check the child’s availability or the precedence of a second `--count`. It does not qualify the project for publication.

Try `taffish src/main.taf @count: 'sample A' '' @:`. The child compilation line should include `--count 3 'sample A' ''`. The last two arguments contain a space and an empty string, respectively. Whether they reach the final tool intact depends on [how the child forwards them](taf-script-tutorial.en.md#wrapper-calls).

## `[[taf: ...]]`

Syntax:

```text
[[taf: taf-command args...]]
```

Prefer exact versioned commands in published flows:

```taf
[[taf: taf-fastqc-v0.12.1-r1 fastqc sample.fq]]
```

Since TAFFISH 0.11.0, inline delimiters must appear in the **source**, not in a parameter value. A value containing `]]` or `[[taf:` cannot end or create a call. A full source comment line is not scanned; a trailing shell comment on a code line is not covered by that rule. `taf check` and `taf build` discover static dependencies without executing the call. This is a parsing rule, not shell escaping; see the [parameter examples](taf-script-tutorial.en.md#built-in-parameters).

During development, the base command can be used:

```taf
[[taf: taf-fastqc fastqc sample.fq]]
```

For official releases, fixed versions are recommended because:

- The index can record dependencies explicitly.
- `taf install` can install the correct versions.
- Future upstream app releases will not silently change workflow behavior.

Place `[[taf: ...]]` at the actual call site where the tool is executed. A good
mental model is: write the flow as ordinary shell first, then replace each core
bioinformatics command with `[[taf: taf-xxx-vA.B.C-rN ...]]`.

Example:

```taf
export bam flagstat log
if [[taf: taf-samtools-v1.23.1-r1 samtools flagstat '"$bam"' ]] </dev/null > "$flagstat" 2> "$log"; then
    :
else
    echo "samtools flagstat failed; see $log" >&2
    exit 1
fi
```

Inside loops, call the dependency inside the loop body where that step really
runs:

```taf
export bam mapq
while IFS="$(printf '\t')" read -r sample_id bam || [ -n "$sample_id" ]; do
    [[taf: taf-rseqc-v5.0.4-r2 bam_stat.py -i '"$bam"' -q '"$mapq"' ]] \
        </dev/null \
        > "$outdir/03_results/rseqc/$sample_id.bam_stat.txt" \
        2>> "$outdir/01_logs/steps/03_rseqc.log" || exit 1
done < "$outdir/00_inputs/bam_files.tsv"
```

Do not collect all `[[taf: ...]]` calls in an `if false` block, dummy block, or
"dependency declaration" section at the top of the file and then run them
indirectly through `taffish_step_*`, `*_STEP`, `TAF_CMD`, or bare
`taf-xxx-v...` wrappers. That pattern may expose dependencies to the compiler,
but it hides the real execution path from the source code and weakens review.

In formal flows, apart from a small amount of shell/coreutils usage, any
bioinformatics, statistical, plotting, database, model, or other domain tool
that a user would otherwise need to install should first be versioned as a taf
app and then called through a real call-site `[[taf: ...]]`. In other words, the
flow source should show which taf app, which version, and which arguments are
used for a step. That information should not appear only in documentation,
`commands.sh`, or an indirect variable.

When the generated Flow runs, each block compiles inline calls before executing its body. The child wrappers above join arguments into shell text. Writing `'"$bam"'` leaves `"$bam"` for the child script to expand at runtime. Writing just `"$bam"` would read the variable before the loop supplies the path. Export the variables before running the step.
Inside `while read ... < file` loops, add `</dev/null` to taf calls
so a tool or container entrypoint cannot consume the loop input.

For variable-length argument lists, prefer a small number of explicit branches
so the `[[taf: ...]]` call remains fixed and readable. If the number of
arguments can only be known at runtime, write a concrete helper script under
`<outdir>/02_intermediate/` and execute it through the relevant taf dependency at
the real call site, for example:

```taf
export script
[[taf: taf-tool-vX-rY sh '"$script"' ]] </dev/null
```

This keeps dependency execution auditable; `commands.sh` remains provenance text
only.

## `@:` Parameter Blocks

Flows often need to connect user-facing domain parameters with low-level tool parameters. `(@:)` block parameters are designed for this.

This example illustrates argument placement only. It assumes validated names without spaces or shell metacharacters and a dedicated output directory. Real projects also need path and overwrite checks.

```taf
ARGS
<!(--/-i)input>
<!(--/-o)outdir>
<(--/-t)threads>
  4

<(@:)fastqc-step>

RUN
<taffish>
mkdir -p ::outdir:: || exit 1
[[taf: taf-fastqc-v0.12.1-r1 fastqc --threads ::threads:: --outdir ::outdir:: ::input:: ::(@:)fastqc-step::]]
```

`(@:)fastqc-step` creates a step parameter slot named `fastqc-step`. In formal
flows, this slot should be empty by default: stable parameters managed by the
flow itself, such as `threads`, `outdir`, and `input`, are written directly in
the command body. `::(@:)fastqc-step::` is only for native FastQC arguments that
the user explicitly appends for this run.

- `threads` is exposed as a common top-level flow parameter.
- `outdir` and `input` are part of the flow-managed contract.
- `fastqc-step` is an advanced argument slot and expands only when the user
  passes `@fastqc-step: ... @:`.

Inside an `ARGS` body, prefer `::name::` for ordinary parameter references. `@name` and `@{name}` are also supported, but they are better reserved for default-value composition such as `::(--/-p)prefix=out-@{input}::`.

This pattern is useful because it:

- Exposes stable, common, result-relevant settings as top-level flow parameters.
- Keeps the upstream executable and flow-managed arguments explicit in `RUN`.
- Avoids promoting every low-level tool argument into a top-level flow concept.
- Lets advanced users pass extra tool arguments without disrupting the workflow structure.

If a flow has multiple steps, create one block parameter per step, such as `fastqc-step`, `align-step`, and `call-variants-step`. A block parameter should correspond to one clear step.

For formal flows, this should be treated as the default rule: each real
analytical `[[taf: ...]]` call site that affects results, resource use, or major
report content should have a unique and descriptive `(@:)<step-name>` parameter
block, and the call site should include `::(@:)<step-name>::`. Version probes,
dependency anchors, and very lightweight existence checks may be exceptions
when they do not carry real analytical semantics.

If the same taf app is called multiple times in one flow, split block names by
call site. For example, one `taf-salmon` dependency may need
`salmon-index-step`, `salmon-quant-pe-step`, and `salmon-quant-se-step`. Do not
use one broad `salmon-step` or `extra-step` to control semantically different
calls.

`@:` blocks are advanced entry points for passing native low-level tool
arguments. They should not be required for normal execution.
`::(@:)<step-name>::` must expand to nothing by default; do not prefill it in
flow source code, templates, shell variables, or helper scripts. Default tool
arguments that belong to the flow should be written directly in the command body
and documented as normal behavior. A flow should run its standard path, produce
results, reports, and provenance with only domain parameters and common options.
User-supplied step parameters should also be recorded in `commands.sh`,
`run.manifest.json`, or equivalent provenance.

If a step must execute the underlying tool through a helper script,
`::(@:)<step-name>::` should be included in the real tool command generated by
that helper script, not merely appended after `sh "$script"`. Otherwise the
user's low-level arguments may never reach the intended tool.

## Dependency Declaration

In `taffish.toml`, use an **unquoted, unversioned command name** as the key and a double-quoted full version as the value. Core implements a restricted TOML subset. Quotes in `"taf-fastqc"` become part of the key, so it fails the `taf-` prefix check. Do not paste JSON keys from the Index into TOML.

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

- `taf-fastqc = "0.12.1-r1"` maps to `taf-fastqc-v0.12.1-r1`. The separator is `-v`. Preserve any leading `v` in the version itself: `taf-demo = "v0.1.0-r1"` maps to `taf-demo-vv0.1.0-r1`.
- If the version contains `-v`, declare it before building. For `taf-demo-v1-v2-r1` to mean release `1-v2-r1` of `taf-demo`, declare `taf-demo = "1-v2-r1"`. Also declaring `taf-demo-v1 = "2-r1"` makes the call ambiguous and stops both checking and building. Keep only the intended identity.
- `"latest"` is available during development but does not pin a release. For a published Flow, pin both the call and the declaration. An exact declaration alone does not turn an unversioned call into a versioned one.

## Multiple Versions

One flow may require multiple versions of the same app:

```taf
<taffish>
[[taf: taf-align-v2.0.0-r1 align old.fq]] || exit 1
[[taf: taf-align-v2.1.0-r1 align new.fq]]
```

Then `[dependencies]` should use an array:

```toml
[dependencies]
taf-align = ["2.0.0-r1", "2.1.0-r1"]
```

This means both versions are required. It is not an alternatives list.

<a id="mixed-calls"></a>

### Compare a pinned command with the default

During development you may want to compare one release with the current default. For example, in a test Flow use the following main file.

```taf
<taffish>
[[taf: taf-fastqc-v0.12.1-r1 fastqc --version]] || exit 1
[[taf: taf-fastqc fastqc --version]]
```

Here `fastqc --version` goes to the tool. Inline calls add `--compile` automatically. Do not add the launcher’s `--` or it will become an argument to the child script. Declare both choices explicitly in `taffish.toml`.

```toml
[dependencies]
taf-fastqc = ["0.12.1-r1", "latest"]
```

Since 0.13.1, mixed calls can preserve an explicitly declared `latest`. Build twice and check that the dependency list still contains both entries, even if you reverse the call order. Both commands may resolve to the same release. The manifest guides installation. The generated shell still calls the names in your source. To reproduce a specific release, use its full launcher name at every call site and check which executable your `PATH` selects.

## Dependency Sync

`taf check` scans inline calls in static `<taffish>` blocks of the file named by `[package].main` (normally `src/main.taf`). It reports missing declarations and exact version mismatches without correcting the manifest. Review the call sites and versions first.

**Building writes files.** Preserve the original manifest before running:

```sh
taf build
taf check
```

A Flow launcher build synchronizes `[dependencies]` before checking the build cache. Starting with 0.13.2:

- If the dependency commands and corresponding versions match, `taf build` leaves the file and its comments untouched.
- If they differ, the build regenerates the section, writes a temporary UTF-8 file in the same directory, preserves permissions and atomically replaces `taffish.toml`. Review the diff even if the launcher reports `up_to_date`. Stale entries and comments in that section may be gone.

A manual declaration without a recognized call in the main file can disappear. Do not use a dummy call to retain it. Older Linux/LispWorks builds could truncate files when rewriting non-ASCII text. Back up the manifest before rebuilding with an older version and restore a damaged file from a known good copy.

## Install Behavior

An indexed installation resolves and installs dependencies for the selected Flow version first, then the Flow. Every version in an array is required. Preview an indexed release, for example:

```sh
taf install --dry-run bam-qc-flow 0.2.0-r1
```

A preview does not install or test execution. Installing a local project with `taf install --from .` does not use the public index or install dependencies for you. Before running, check each full version and scope with `taf which`.

## Inspect steps with MCP

On a [read-only connection](taffish-mcp.en.md), ask `taffish_get_help` for `topic=flow` and `section=Quick start`. To preview a draft with `taffish_compile_source`, send sample values as a string array in `args`, without a command name. For a missing required position, check `error.message` and any `error.hint`.

**Locate a step in the source.** Pass the main file’s `path` to `taffish_summarize_file` or use `taffish_summarize_source` for source text. Check `flow.issues` first, then read `flow.steps` in source order. Add `step=1` to look up child help for the first call. Inline calls compile before the outer body runs. The shell controls execution order.

**Trace the streams.** Connect the pipe first, then apply `redirects` from left to right. In `a | b < file > log 2>&1`, `b` reads from `file`. Opening `log` can truncate existing content. Both standard output and standard error from `b` then go to that file. Even if `streams.stdout` for `a` points to a pipe, that alone cannot establish that data reached `b`.

A multiline pipe, a heredoc body or a dynamic argument block can leave a step marked `shell=partial` and `streams=null`. Stream destinations can be unknown even when `flow.issues` is empty. Check the generated shell and every redirection, then verify actual results.

**Choose the child help lookup that fits the question.**

- For a source step, read `flow.child.status` first. The counter exercise above returns `unavailable` if the child app is absent. When present, use `flow.child.help_query` to call `taffish_get_app_interface`. If a `classic` connection used a per-request `userHome` or `systemHome` for the step, follow up on a server configured with the same installation directory.
- For a public argument block in an installed Flow, call `taffish_get_app_interface` with the parent release’s target, scope, `interfaceSha256` and `provenanceSha256`. Specify the entry, scenario and `slot`. When `slotResolution.helpResolved=true`, pass only the arguments from `slotResolution.helpQuery` to read child help. To inspect a further slot, include the previous hop’s `trail` and specify the child scenario and slot. Test argument forwarding separately. `dispatch=flow` supports previews only.

## Design Advice

- Keep each flow focused on one clear analysis task.
- Use exact versioned taf commands in published flows.
- Expose a compact set of user-facing parameters.
- Use `@:` block parameters to group per-step tool arguments.
- Split complex logic into tool apps or subflows.
- Keep `[dependencies]` synchronized with `src/main.taf`.
- Document input, output, and expected files in `docs/help.md`.

Avoid:

- Calling undeclared system commands directly in a flow.
- Mixing many environment assumptions inside one flow.
- Depending on unversioned app commands in official releases.
- Treating dependency arrays as alternatives.
- Hiding important behavior in undocumented shell fragments.

## Common Mistakes

`taf check` reports a missing dependency:

- Run `taf build` to sync dependencies.
- Check whether `src/main.taf` uses exact versioned commands.
- Check whether `[dependencies]` was edited manually.

Install succeeds but the flow fails:

- Check each installed dependency by full version, for example `taf which fastqc 0.12.1-r1`.
- Confirm the flow calls exact versioned commands.
- Confirm container images for tool dependencies are public and pullable.

Same app appears twice:

- Check `[dependencies].taf-x`.
- Use an array only when both versions are truly required.
- Do not use arrays to mean "choose one".
