# TAFFISH Flow Developer Guide

[English](taf-flow-developer-guide.en.md) | [中文](../zh/taf-flow-developer-guide.cn.md)

This guide covers design, testing and publication of official Flows. Start with the [dependency exercise](flow-dependencies.en.md#basic-form) to inspect a child call. Define the inputs, results, failure handling and optional arguments, then use the [Flow checklist](taf-flow-curation-checklist.en.md). Examples target Core 0.13.2. Official reporting, directory and test conventions go beyond what the compiler enforces.

## 1. What a flow is

TAFFISH is rooted in command-level reproducibility. A taf-tool packages one upstream command as a reproducible executable. A taf-flow connects several already-packaged commands into a stable, transparent, auditable data path.

taf-flow apps are good for:

- Common bioinformatics starter workflows.
- Teaching, training, method reproduction, and standard QC.
- Lightweight production runs when the steps and outputs are stable.
- Reference implementations for common tool combinations in one domain.

taf-flow apps should not pretend to be full workflow engines:

- They do not aim to replace complex DAG scheduling, cloud batch execution, task-level caching, or dynamic module substitution.
- They should not hide many unpackaged tools inside one flow image.
- They should not embed large databases, reference genomes, or volatile online resources in the image.
- They should not claim to replace Nextflow, Snakemake, Cromwell, or similar workflow systems.

A good taf-flow makes the input contract, commands, versions, output directory, logs, and interpretation boundaries obvious.

## 2. When to create a flow

Create a flow app when:

- It contains at least two taf-tools with a real data handoff.
- The target task is common in bioinformatics practice, such as sequencing QC, post-alignment QC, RNA-seq expression quantification, or assembly QC.
- The input formats and output layout can be defined stably.
- Dependencies already exist in Hub, or can be added first.
- A tiny fixture can run through a real path.

Avoid creating a flow app when:

- It is only a renamed single-tool wrapper.
- It requires heavy manual interaction or GUI operation.
- It downloads critical resources online during normal execution.
- It needs frequent core module swaps without a stable interface.
- The field has no clear practice yet and a default flow would mislead users.

## 3. Standard project layout

Start in a new working directory. The project directory is `example-flow`; the command is `taf-example-flow`.

```sh
taf new example-flow --flow
```

```text
example-flow/
  taffish.toml
  src/
    main.taf
  docs/
    help.md
    interface.cwl          # TAFFISH 0.13.0+
  README.md
  LICENSE
  .gitignore
  release.md
  target/
    .gitkeep
```

Both `pipe` and `command_mode` default to `false`. When a Flow only calls child apps, each child selects its own runtime. The parent can omit `--docker`.

If the parent builds its own image, add `--docker` when creating the project. This adds `docker/Dockerfile`, container metadata and `.github/workflows/build-image.yml`. The `--no-actions` flag omits only the workflow. **The main file still starts with `<taffish>`.** Give the step that uses the image a static container tag matching `[container].image` and replace the `[smoke]` placeholders. If you only replace the placeholders, `taf check` still reports that the main file does not use the image.

Add `tests/smoke.sh`, `tests/fixtures/` and, if needed, `tests/formal.sh` yourself. The generator does not supply analysis steps, test data or acceptance criteria. `release.md` contains local release notes and is ignored by default. Track only `.gitkeep` under `target/`.

`[package].main` names the Flow entry point and defaults to `src/main.taf`. A Flow usually exposes a stable interface for its task.

```text
taf-ngs-qc-flow-v0.2.0-r1 --sample sample1 --reads1 R1.fq.gz --reads2 R2.fq.gz --outdir qc-out --threads 4
```

`docs/help.md` is printed directly by `taf-xxx --help`, so it must be plain terminal manual text. Do not use Markdown headings, fenced code blocks, Markdown links, or tables there.

## 4. Output directory rule

Official flow apps must use one explicit output directory. The following
five-layer tree is the recommended baseline:

```text
<outdir>/
  00_inputs/
  01_logs/
  02_intermediate/
  03_results/
  04_reports/
  run.manifest.json
```

All generated files must live under `<outdir>/...`. A flow should not scatter logs, temporary files, indexes, reports, or results in the current directory.

Recommended rules:

- `--outdir` should be required.
- If `<outdir>` already exists, refuse by default.
- If overwrite is supported, require an explicit `--force`.
- If resume is supported, require an explicit `--resume` and document which steps can be reused.
- Temporary files should live under `<outdir>/02_intermediate/` or `<outdir>/.tmp/`.
- Inputs and references may be read outside `<outdir>`, but must not be modified.

Recommended baseline output layout:

```text
<outdir>/
  00_inputs/
    samples.tsv
    input_files.tsv
  01_logs/
    flow.log
    steps/
      01_fastqc.log
      02_trim.log
      03_multiqc.log
  02_intermediate/
    trimmed/
  03_results/
    fastqc/
    alignments/
    counts/
  04_reports/
    multiqc_report.html
    flow_summary.tsv
    methods.txt
    versions.tsv
    commands.sh
  run.manifest.json
```

`04_reports/` is the recommended baseline report directory. This guide uses
`<report-dir>` for the authoritative report directory mapped by the current
flow; in the baseline, `<report-dir>` is `<outdir>/04_reports`. An extended
profile may use `<outdir>/05_reports`, `<outdir>/report`, or another stable
mapping when needed, but that mapping must be recorded explicitly in README,
the output schema, and the artifact manifest. Input snapshots, logs,
intermediate files, final results, reports, and provenance must remain
separate. Each artifact has one canonical path; baseline and extended paths
must not both act as authoritative copies.

If a flow generates a final HTML report, prefer a self-contained / standalone
HTML by default: inline the main CSS, JavaScript, logo, PNG/SVG figures, key summary
tables, and explanatory text so users can copy the single HTML file and still
read the main results offline. Full matrices, PDF plots, logs, and other audit
artifacts should remain under `<outdir>` according to the output schema.
Reports, raw MultiQC reports, `commands.sh`, `versions.tsv`, `methods.txt`, and
other report-side artifacts go in the mapped `<report-dir>`, while
`run.manifest.json` remains at the `<outdir>` root. Links from the HTML to these
files are useful enhancements, but should not be required for reading the main
report.

Image embedding must be verifiable, not merely look like a `data:image`
prefix. Reader-facing `<img>` elements should use non-empty payloads with exact
`data:image/...;base64,...` MIME types. Empty payloads and core formats such as
WebP embedded as `application/octet-stream` are report failures.

New official production flows use a renderer-first path: pin the complete
immutable `taffish-report-render` identity at the real `[[taf: ...]]` call
site, generate HTML natively from structured TOML/JSON, and do not maintain a
project finalizer or private HTML/CSS/JavaScript. At minimum run
`validate-spec`, strict `lint --json --fail-on-warn`, `explain --json`, a
semantic JSON/TOML round trip when applicable, `render --validate`,
`inspect-html --json --validate`, `list-assets --json`, and an independent
report receipt. Old shell helpers are legacy/template contract fixtures, not the
default route around the renderer for a new flow.

For official reports, use the shared TAFFISH flow-report template contract
rather than inventing a one-off report for each flow. Domain-specific reports
may add their own scientific sections, but the shell, language switch, left
navigation, dashboard, quality gates, warnings and limitations, plot cards,
table previews, deliverable grouping, provenance, and standalone-HTML behavior
should stay consistent. This keeps reports readable and auditable across
different TAFFISH flows.

"Following the template" means preserving its structural shell and component
vocabulary, not only producing a visually similar page. Keep
`data-template="taffish-flow-report"`, `.report-shell`, `.report-sidebar`,
`.report-main`, `.brand-link`, `.language-switch`, `.section-nav`,
`.sidebar-external`, `.hero`, `.section`, and `.report-footer` with their
intended semantics. The real TAFFISH logo, navigation, language switch,
external links, footer, palette, spacing, and card components should come from
the template. Domain content may extend the main sections, but should not
reimplement the sidebar, navigation, language switch, or subreport cards.
Acceptance should confirm that navigation order matches section order,
subnavigation does not jump back to a stale parent section, subreport buttons
fit their labels, long paths and table names wrap inside cards, and status
words such as `WARN` do not split across lines. Supplementary structural checks cannot replace renderer validation, an independent report receipt, or visual and interaction checks in an ordinary browser. They should not be runtime dependencies of an installed Flow.

If the report needs to provide real HTML/QC subreports generated by tools such
as MultiQC, FastQC, or Qualimap, prefer embedding the original HTML bundle into
the main report rather than writing a look-alike proxy page. The main report may
open the subreport through a normal link or button, but the subreport should run
in a separate local page so its CSS and JavaScript do not pollute the main
report. For JavaScript-heavy reports such as MultiQC/Plotly, avoid using a top
level `blob:` page, iframe, or `srcdoc` as the default delivery path because
some plot initialization code may behave differently there and leave sections
blank. A safer default is to open a blank new page on user click and write the
embedded original HTML into that document.

Embedding a subreport is not only hiding a link. A report-flow should record the
source path, original size, embedded size, status, and unresolved resources for
each subreport. The payload JSON inside the main HTML must parse completely and
must not be truncated by nested `</script>` content. For self-contained
single-file MultiQC/FastQC reports, the embedded payload should normally match
the original HTML bytes or hash unless the documentation explains a necessary
conversion. For large interactive QC reports, prefer static payload/resource
checks and manual checks in an ordinary browser when needed; do not treat one
automated browser click failure on a large real MultiQC page as the only
acceptance signal.

If these reports are committed as public examples to GitHub Pages or a similar
static documentation repository, also run repository-level hygiene checks:
generated HTML should pass `git diff --check`; HTML, manifests, commands,
provenance files, and embedded-subreport indexes should not expose maintainer
absolute paths such as `/home/...`, `/Users/...`, or temporary directories; use
stable placeholders or relative paths in public examples. A single standalone
HTML report may exceed GitHub's 50 MB recommendation when it intentionally
embeds QC subreports, but this should be a conscious delivery choice; ordinary
tracked files should not approach GitHub's 100 MB hard limit. If a report gets
near that limit, consider a smaller public example, splitting the case, using
external artifacts, or linking full raw outputs from the main report.

## 5. Input design

Flows may support a simple mode:

```text
taf-ngs-qc-flow-v0.2.0-r1 --sample sample1 --reads1 sample_R1.fq.gz --reads2 sample_R2.fq.gz --outdir qc-out
```

They may also support a sample-sheet mode:

```text
taf-rnaseq-expression-flow-v0.2.0-r1 --samples samples.tsv --index ref-out/03_results/salmon_index --tx2gene ref-out/03_results/tx2gene.tsv --outdir rnaseq-out
```

Sample sheets should be stable TSV files, for example:

```text
sample_id	read1	read2	condition
S1	data/S1_R1.fq.gz	data/S1_R2.fq.gz	control
S2	data/S2_R1.fq.gz	data/S2_R2.fq.gz	treatment
```

Validate at least:

- Required parameters.
- File existence and readability.
- Empty, duplicate, or unsafe sample names.
- Paired-end consistency.
- Expected sample-sheet columns.
- Relative path semantics.

Recommended rule: relative paths inside a sample sheet are resolved relative to the sample sheet location, not the process working directory.

## 6. References and databases

Reference genomes, annotations, indexes, databases, and models usually should not be baked into the flow image. Pass them as parameters:

```text
--reference genome.fa
--gtf genes.gtf
--index star-index/
--database kraken2-db/
```

Document:

- Required format and source expectations.
- Whether indexes must be prepared in advance.
- Whether indexes must match tool versions.
- How resource size affects disk, memory, and runtime.
- Whether the flow reads, creates, or reuses indexes.

Normal execution should not download critical resources from the network. Online preparation should be a separate step or a separate data app / data bundle.

## 7. Dependency declarations

Flow apps must declare taf-tool dependencies explicitly. Do not depend on bioinformatics commands from the host PATH.

Use unquoted base command names as keys and full package versions as values in `taffish.toml`. The three calls below are version probes only:

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
taf-fastp = "1.4.0-r1"
```

Call dependencies from `src/main.taf`:

```taf
[[taf: taf-fastqc-v0.12.1-r1 fastqc --version]] || exit 1
[[taf: taf-fastp-v1.4.0-r1 fastp --version]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc --version]]
```

`taf check` compares calls with declarations without editing the manifest. Review the main file, preserve the original manifest, [synchronize dependencies](flow-dependencies.en.md#dependency-sync) with `taf build`, inspect the diff and repeat `taf check`. Matching dependencies leave the manifest untouched. Changes may remove stale entries and comments in that section. See [dependency declarations](flow-dependencies.en.md#dependency-declaration) for multiple versions and versions containing `-v`. If you [compare a fixed version with a default](flow-dependencies.en.md#mixed-calls) during development, pin each call before publishing.

More importantly, put `[[taf: ...]]` at the actual call site. Implement the flow
as ordinary shell control flow first:

```sh
samtools flagstat "$bam" > "$flagstat"
```

Then replace the core bioinformatics command with the taf call. This separate fragment also needs `taf-samtools = "1.23.1-r1"` and assumes the paths have been assigned:

```taf
export bam
[[taf: taf-samtools-v1.23.1-r1 samtools flagstat '"$bam"' ]] > "$flagstat"
```

This child launcher joins arguments into shell text. Writing `'"$bam"'` lets the child script read the exported path at runtime. Inline calls add `--compile` automatically. Omit the `--` you would use to run the launcher directly. Compare [terminal, Flow and MCP inputs](taf-script-tutorial.en.md#wrapper-calls) to check quoting and argument boundaries.

Do not place all `[[taf: ...]]` calls in an `if false` block, dummy block, or
separate "dependency declaration" area and then execute them indirectly through
`taffish_step_*`, `*_STEP`, `TAF_CMD`, or bare `taf-xxx-v...` wrappers. That
source shape is harder to audit and can disconnect the real data path from the
dependency call. `commands.sh` may record user-readable command text, but the
actual execution path in `src/main.taf` must show `[[taf: ...]]` at the call
site.

Small shell/coreutils usage is acceptable for file and table handling. Core bioinformatics commands must come from explicit TAFFISH dependencies.

More generally, any non-shell-native command that ordinary users would need to
install on the host should not become a hidden flow dependency. Wrap it first as
a tool app or data app, then call it from the flow through `[[taf: ...]]`.

## 8. Parameter design

Group parameters into three layers:

- Required: input files or sample sheet, references/databases/indexes, output directory.
- Common options include `--threads`, `--min-quality`, `--keep-intermediate`, `--force` and `--resume`.
- Advanced: `@fastqc-step:`, `@align-step:`, `@count-step:`, `--dry-run`.

Common, stable parameters that affect resources or result interpretation should
be exposed as top-level flow domain parameters. The full native argument surface
of low-level tools should not usually be expanded into many top-level
`--extra-*` options. Instead, group it by real execution step with step-scoped
`@:` blocks. This fragment illustrates argument placement only. It assumes validated paths without spaces or shell metacharacters and an output directory dedicated to this run:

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

Each real analytical `[[taf: ...]]` call site that affects results, resource
use, or major report content should have a unique `(@:)<step-name>` block, and
the call site should include `::(@:)<step-name>::`. If the same taf app is used
multiple times in one flow, split blocks by purpose, for example
`salmon-index-step`, `salmon-quant-pe-step`, and `salmon-quant-se-step`; do not
use one broad `salmon-step` to control semantically different calls.

`@:` blocks are advanced escape hatches. They should not be required for normal
execution. `::(@:)<step-name>::` must expand to nothing by default; do not
prefill it in source code, templates, shell variables, or helper scripts. Default
low-level tool arguments that belong to the flow should be written directly in
the command body and documented as normal behavior. Only when the user explicitly
passes `@step-name: ... @:` should this slot append extra native tool arguments
for that run.

For an advanced or umbrella flow whose real call site invokes another taf
subflow, do not merely append one `::(@:)<subflow-step>::` outside that
subflow. If the parent already exposes the subflow's stable CLI parameters as
top-level options, the outer slot usually adds no meaningful control. Bridge
the tool-step blocks already exposed by the subflow instead:

```taf
ARGS
<!(--genome)genome>
<!(--annotation)annotation>
<!(--/-o)outdir>
<(@:)index-agat-convert-step>
<(@:)index-gffread-gtf-step>

RUN
<taffish>
[[taf: taf-rnaseq-index-flow-v0.2.0-r1 --genome ::genome:: --annotation ::annotation:: --outdir ::outdir:: @agat-convert-step: ::(@:)index-agat-convert-step:: @: @gffread-gtf-step: ::(@:)index-gffread-gtf-step:: @: ]]
```

A supplied block encodes each argument separately. Do not quote the whole block. When both parent and child use blocks, values with spaces and empty strings can pass through intact. If a later step joins shell text with `::*ARGV*::` or command mode, recheck what the final tool receives.

Here, the parent slot `index-agat-convert-step` is forwarded to the subflow's
`agat-convert-step`. Prefix parent slots with the parent step or subflow name
so identically named tool steps from different subflows remain distinct. Keep
an outer `@<subflow>-step:` passthrough only when the subflow itself exposes a
new mode, debugging switch, or future black-box extension; it does not replace
bridging the internal tool-step blocks.

Without any `@step:` arguments, a flow should still run its default path and
produce standard results, reports, and provenance. User-supplied step parameters
must be recorded in `commands.sh` and `run.manifest.json`, and, when useful, in
`methods.txt` or the flow summary. Documentation should explain which low-level
`[[taf: ...]]` call each public `@step:` controls, which arguments are
flow-managed contract parameters, and which are expert-level native tool
arguments.

If a flow exposes any public `@step:` blocks, make them discoverable in both
user-facing documents:

- In `docs/help.md`, add a short plain-text `Advanced step passthrough` section
  that lists every supported `@xxx-step: ... @:` slot and the native call site
  it controls. Keep it concise; terminal help should identify the escape hatch,
  not replace upstream manuals.
- In README, add an `Advanced Per-Step Passthrough` or equivalent section that
  explains that slots default to empty, are unnecessary for normal runs, and
  only affect the named call site when explicitly passed. Include a slot table,
  one or two concrete examples, and links back to this guide and the curation
  checklist.

When adding, renaming, or removing `::(@:)<step-name>::` in source code or a
generated helper script, update `docs/help.md`, README and `docs/interface.cwl` together.

## 9. Data flow

Flow documentation should explain each step in input-tool-output form:

```text
Step 1. Input validation
Input: user parameters, sample sheet, reference files
Output: 00_inputs/input_files.tsv, 01_logs/flow.log

Step 2. Raw read QC
Input: FASTQ
Tool: taf-fastqc
Output: 03_results/fastqc/

Step 3. Report aggregation
Input: 03_results/fastqc/
Tool: taf-multiqc
Output: <report-dir>/multiqc_report.html
```

Keep step logs separate, for example:

```text
01_logs/steps/01_validate_inputs.log
01_logs/steps/02_fastqc.log
01_logs/steps/03_multiqc.log
```

## 10. Provenance outputs

Every formal flow should produce the following provenance files.

`commands.sh` records the key commands that actually ran:

```text
<report-dir>/commands.sh
```

Keep command order aligned with flow steps, include actual parameters, omit
tokens and passwords, and treat it as an audit record rather than a guarantee
that the text can be replayed unchanged in every environment.

`<report-dir>/versions.tsv` records the Flow and its dependencies. Separate the three columns with tabs:

```text
tool	version	source
taf-ngs-qc-flow	0.1.0-r1	taffish flow
taf-fastqc	0.12.1-r1	taffish dependency
taf-multiqc	1.35-r2	taffish dependency
```

`run.manifest.json` records structured information about the run:

```json
{
  "flow": "ngs-qc-flow",
  "flow_version": "0.1.0-r1",
  "started_at": "2026-05-20T10:00:00+08:00",
  "outdir": "qc-out",
  "inputs": [],
  "parameters": {},
  "dependencies": [],
  "outputs": []
}
```

`<report-dir>/methods.txt` gives users a concise description suitable for lab notes or a
methods draft. It does not replace a paper's methods section, but should name
the main tools, versions, important parameters, and result locations.

`<report-dir>/flow_summary.tsv` summarizes the most important sample-level or project-level
results for quick inspection.

## 11. Error handling

Flows should fail early and clearly.

Recommended checks:

- Missing required parameters show short usage.
- Missing inputs identify the exact path.
- Existing output directory is rejected by default.
- Sample-sheet errors identify line and column when possible.
- Dependency failures identify step name and log path.
- Missing or empty key outputs are treated as failure.

To preserve a step’s exit code, save `taf_status=$?` in the failure branch of an `if` statement before reading the log. Success from `tail` or the last command in a pipeline does not establish that the step succeeded. Check that the outputs came from this run.

Avoid silently continuing after a failed step, auto-overwriting prior results, dumping only a long upstream stack trace, or leaving temporary files in the current directory.

## 12. Resource requirements

README and help should state minimum and recommended resources:

```text
Resources:
  Small test: 2 CPU, 4 GB RAM, 2 GB disk
  Typical run: 4-8 CPU, 8-32 GB RAM
  Disk: at least 2-5x input FASTQ size, depending on intermediate retention
```

Relate resources to data scale:

- FASTQ flows: read count and compressed file size.
- Alignment flows: genome size, index size, and sample count.
- RNA-seq flows: sample count, sequencing depth, and reference index.
- Metagenomics flows: database size.
- Assembly flows: read depth and genome size.

Call out known bottleneck steps directly.

## 13. Smoke tests and fixtures

Flow smoke tests must do more than `--help`.

They should check:

- The flow command starts.
- Main dependency versions are visible.
- A tiny fixture runs through a real path.
- Key output files exist.
- `<report-dir>/commands.sh`, `<report-dir>/versions.tsv`, and
  `<outdir>/run.manifest.json` exist.
- The current directory is not polluted by unexpected files.

Fixtures should be tiny. They validate packaging, dependencies, paths, and minimal function, not full scientific correctness.

For local flow maintenance, smoke tests should default to the Podman backend:

```sh
export TAFFISH_CONTAINER_BACKEND="${TAFFISH_CONTAINER_BACKEND:-podman}"
```

This is a smoke script default, not Core’s default order. Keep an existing user or CI setting. Starting with 0.13.2, an explicit `taf run -b podman` takes precedence over the environment variable and reaches each automatically compiled inline call, even through a parent Flow with no container. Tags including `container` follow the request; a concrete tag such as `<docker:...>` still selects Docker. Check local images step by step using the [backend selection rules](container-apps.en.md#backend-selection).

Tool app builds and generated tests may continue to use Docker. Flow apps, however, usually compose existing taf-tools and locally prepared images, so smoke tests should not call `docker pull`, `podman pull`, or otherwise re-download dependency images. If a dependency image is missing, fail clearly and tell the user to prepare dependency app images or choose another backend explicitly.

## 14. Documentation requirements

Each flow app needs at least:

- README for repository and web readers.
- `docs/help.md` for terminal use.
- Input examples.
- Output directory explanation.
- Step-by-step data flow.
- Minimum and recommended resources.
- Limitations and non-goals.
- Smoke fixture scope.

README may use Markdown. `docs/help.md` must stay plain terminal manual text.

### From template to release-specific help

1. `taf new` creates an English CWL v1.2 `help-v1` template in UTF-8 JSON. Initially `taffish:status` is `template` and `taffish:entryCoverage` is `unknown`. Verify the repository, package, command, full version and entries. Describe the parent Flow’s inputs, at least one basic use with a complete example, results and possible writes. Record evidence and gaps. Changing the status alone is insufficient.
2. Set `taffish:form.entry.dispatch` to `flow` for the orchestration entry. Omit `slots` for a fixed call without user-supplied blocks. For exposed blocks, record `key`, `marker`, applicable scenarios (`uses`), `doc` and `evidence` in `taffish:form.slots`. When the child entry is known, identify its repository, package, full version, command and entry in `target`. Mark child inputs already supplied by the parent in `provided`. Child options and defaults belong in the child description.
3. If the target is unknown, omit `target` and `provided`, document known forwarding behavior, lower coverage for the affected dimension and record a dedicated `impact=review` gap that lists this slot’s `key` in its `slots` array in `taffish:coverage.gaps`. Add a binding gap if faithful forwarding is uncertain. Slot metadata does not generate arguments. The source determines where they go.
4. After verification, set the status to `ready` and run `taf check`. A missing description or valid template can still pass local checks. `ready` allows declared partial coverage and does not prove examples ran. [MCP step previews](flow-dependencies.en.md#inspect-steps-with-mcp) cannot replace testing the real launcher with and without forwarded arguments.

## 15. Versioning and publication

When publishing with TAFFISH 0.13.0 or later, include a valid, `ready` `docs/interface.cwl` for the flow’s own wrapper and full packaging version in the release commit. Describe the inputs a user supplies to the flow and the results the flow produces. [App publishing guide](app-developer-guide.en.md#publish)

Before publication, review the [Flow checklist](taf-flow-curation-checklist.en.md) and Git root. Inside another Git repository, the directory containing `taffish.toml` must first become the root of its own Git working tree. Check `git ls-files -- target/` and `git status --short --untracked-files=all`. The commit step uses `git add -A`; ignore rules do not remove previously tracked artifacts.

`taf publish` previews by default. Even a preview or tag-only publication requires the matching `ready` description in the selected commit. An uncommitted file omitted from that commit is insufficient. For `--release`, prepare a valid `release.md` too. A successful preview does not establish publication or indexing.

Advance the release when behavior changes, including:

- Dependency version changes.
- Default parameter changes.
- Output layout changes.
- Major step additions or removals.
- Sample-sheet format changes.
- Result-affecting bug fixes.

Published Git tags, GitHub Releases, image tags, and Hub index records should be treated as immutable. Fixes should advance the release instead of overwriting history.

## 16. Recommended first flow types

`taf-ngs-qc-flow`:

- Omics: general NGS / WGS / WES / RNA-seq pre-QC.
- Input: FASTQ or sample sheet.
- Output: FastQC results, optional trimming results, MultiQC report, sample summary.
- Value: highly reusable for teaching and pre-production checks.

`taf-bam-qc-flow`:

- Omics: aligned DNA/RNA data.
- Input: BAM/CRAM, reference genome, optional BED.
- Output: flagstat, idxstats, coverage, duplication, MultiQC report.
- Value: bridges alignment and downstream variant/expression workflows.

`taf-rnaseq-expression-flow`:

- Omics: RNA-seq expression quantification.
- Input: FASTQ sample sheet, reference index, GTF.
- Output: QC, alignment or pseudoalignment results, count matrices, MultiQC report.
- Value: high demand, but should be documented as a lite/reference flow rather than a full differential-expression project.

`taf-assembly-qc-flow`:

- Omics: genome or metagenome assembly QC.
- Input: assembly FASTA, optional reads, optional lineage/database.
- Output: contig statistics, N50, QUAST/BUSCO-style reports, summary.
- Value: common post-assembly check, with database and resource caveats.

## 17. Common anti-patterns

Avoid:

- Creating `tmp/`, `logs/`, or `multiqc_data/` in the current directory.
- Using host `samtools` or `fastqc` while claiming dependencies are packaged.
- Downloading references by default.
- Baking a 50 GB database into the image.
- Smoke tests that only check `--help`.
- Many reports but no clear `flow_summary.tsv`.
- Documentation that lists commands without explaining output value.
- Aggressive defaults without a clear scope statement.

A good flow does not have to be complex. It should be transparent, auditable, runnable, explainable, and easy to move.
