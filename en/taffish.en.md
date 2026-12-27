# What Is TAFFISH

[English](taffish.en.md) | [中文](../zh/taffish.cn.md)

TAFFISH packages bioinformatics tools and lightweight workflows as versioned shell
commands. For example, `taf-fastqc-v0.12.1-r1` selects FastQC 0.12.1, packaging revision 1.
An older script can still use that revision after an upgrade if you keep it installed.
Reproducing the results also depends on the inputs, parameters, databases and environment.

**TAFFISH 0.13.2** · Check your installation with `taf --version`. [Core releases](https://github.com/taffish/taffish/releases) · Earlier guides [0.13.1](https://github.com/taffish/taffish-docs/tree/v0.13.1) / [0.13.0](https://github.com/taffish/taffish-docs/tree/v0.13.0) / [0.12.0](https://github.com/taffish/taffish-docs/tree/v0.12.0)

The three commands have different roles:

- `taf` finds and installs apps. Authors also use it to create, check, run, build and publish projects.
- `taffish` compiles `.taf` source into an inspectable POSIX shell script.
- `taffish-mcp` provides local inspection and planning over stdio for AI clients. By default it allows management writes but disables execution.

## Table Of Contents

- [Design Goals](#design-goals)
- [Installation](#installation)
- [User And System Scope](#user-and-system-scope)
- [The `taffish` Compiler](#the-taffish-compiler) · [Locate a compiler error](#compiler-feedback)
- [`.taf` File Structure](#taf-file-structure)
- [Parameter Syntax](#parameter-syntax)
- [Built-In Runtime Tags](#built-in-runtime-tags)
- [The `taf` CLI](#the-taf-cli)
- [MCP / AI Integration](#mcp--ai-integration)
- [Runtime Config And Mirrors](#runtime-config-and-mirrors)
- [Open Source And Source Builds](#open-source-and-source-builds)
- [TAFFISH App Project Structure](#taffish-app-project-structure)
- [Recommended Development Workflow](#recommended-development-workflow)
- [Tool Versus Flow](#tool-versus-flow)
- [Current Boundaries](#current-boundaries)

## Design Goals

When you share a script, a colleague can read the tool version from each
versioned command, install that release on another compatible machine and
adapt the inputs and arguments. TAFFISH packages each command with its
usage and runtime requirements.

- Every app has an explicit name, version, release, and command name.
- Every app stores its runtime logic in a `.taf` file.
- Every app can optionally bind to a container image.
- Every app can be built into a versioned command, such as `taf-blast-v2.17.0-r1`.
- Every app can be indexed by TAFFISH Hub and installed with `taf update` / `taf install`.
- Flow apps can declare and call other taf apps for lightweight composition.

Systems such as Nextflow and Snakemake can continue to handle DAG orchestration, scheduling, caching, and
pipeline-level reproducibility while calling installed `taf-*` commands as
ordinary shell commands.

## Installation

Follow [Quick start](quick-start.en.md#install) to choose a platform, source and scope.
Standard personal installations in interactive Bash or Zsh can set up `PATH`
as needed. Add `--no-modify-path` to manage it yourself.
Before upgrading or rolling back, read the
[migration checks](quick-start.en.md#migration), especially for shared history files
and symlinks to personal launcher directories.

After installation, open a new terminal or follow the installer’s instructions
to set `PATH` in the current one. Then check all three programs.

```sh
command -v taf
command -v taffish
command -v taffish-mcp
taf --version
taffish --version
taffish-mcp --version
taf doctor --user
```

The three commands should come from the same installation. Check the installation
receipt if there are multiple builds of one version. Prebuilt programs need no
separate Lisp installation, and not every task needs every tool listed by `taf doctor`.
On upgrade, keep standard launchers if `TAFFISH` or `PATH` selects the new compiler. Regenerate previously exported shell scripts.

| Default location | User installation | System installation |
| --- | --- | --- |
| Core commands | `~/.local/bin` | `/usr/local/bin` |
| App commands | `~/.local/share/taffish/bin` | `/usr/local/bin` |
| Data directory | `~/.local/share/taffish` | `/opt/taffish` |

## User And System Scope

TAFFISH keeps user and system state separate. Scope-aware `taf` commands
support `--user` / `-u` and `--system` / `-s`, and default to user scope on
every invocation. A system-wide binary installation does not make later
commands use system state automatically.

Inspect personal and shared installations separately:

```sh
taf list --user
taf list --system
```

`taf doctor --init` creates missing directories in the selected scope. For shared apps,
use `--system` throughout: index updates, installation, previews, changes and verification.

Writing system state requires appropriate permissions. Queries such as
`taf search --system fastqc`, `taf list --system` and `taf which --system fastqc 0.12.1-r1` normally
do not require elevated privileges. For shared workstations, servers, HPC login nodes, global
completion, configuration inheritance, upgrades, and removal, see
[TAFFISH System Administration](system-administration.en.md).

## The `taffish` Compiler

The direct responsibility of `taffish` is to compile `.taf` code to shell.

It accepts a `.taf` file and command arguments:

```sh
taffish path/to/main.taf [ARGS...]
```

It can also read source code from standard input:

```sh
taffish -- < path/to/main.taf
```

Check version and help:

```sh
taffish --version
taffish --help
```

Save this minimal example as `hello.taf`.

```taf
<shell>
echo "hello from TAFFISH"
```

Compile it:

```sh
taffish hello.taf
```

`taffish` prints the generated shell script. Look for the `echo` line in the output.
To run the script, you would normally use `taf run` or a built `taf-*` command.

<a id="compiler-feedback"></a>

### Locate a compiler error

These examples compile only and never read the sample data file. The first
intentionally omits a required positional argument and should exit with status 1.

```sh
printf '%s\n' '<shell>' 'cat "::$1::"' | taffish --
```

In 0.13.2 the diagnostic points to `::$1::` at line 2, column 6. Keep the
placeholder, pass the path containing a space as one argument and compile again.

```sh
printf '%s\n' '<shell>' 'cat "::$1::"' | taffish -- 'demo reads.txt'
```

Look for `cat "demo reads.txt"`. For your own scripts, use the location and
hints when available to check the source, arguments and generated shell.
Next, try [passing separate input and output arguments](taf-script-tutorial.en.md#diagnose).

## `.taf` File Structure

A `.taf` file is made of lines. Each line is interpreted as one of:

- blank line
- comment line: after leading whitespace, starts with `#`
- primary tag: `ARGS` or `RUN`
- subtag: `<...>`
- ordinary code line

The full structure is usually:

```taf
ARGS
<(--/-n)name>
  world

RUN
<shell>
echo "hello, ::name::"
```

Tags:

- Primary tags: `ARGS` or `RUN`
- Subtags: `<shell>`, `<container:...>`, `<taffish>`, `<taf-app:...>`

If the first effective line is ordinary code, TAFFISH automatically wraps it as:

```taf
RUN
<taffish>
...
```

If the first effective line is a subtag, TAFFISH automatically inserts `RUN`. Therefore the shortest form can be:

```taf
<shell>
echo "hello"
```

## Parameter Syntax

TAFFISH uses `::...::` as parameter slots. During compilation, slots are resolved from user input, defaults, and built-in context.

The shortest form can place slots directly in `RUN`:

```taf
<shell>
echo "input: ::!(--/-i)input::"
echo "name: ::(--/-n)name=world::"
```

The recommended form declares parameters explicitly in `ARGS`, then references them in `RUN`:

```taf
ARGS
<!(--/-i)input>
<(--/-t)threads>
  4

RUN
<shell>
my-tool --input "::input::" --threads "::threads::"
```

Each `<...>` subtag under `ARGS` declares one parameter. The body under the subtag is its default value. User input overrides that default.

Scalars insert raw text. These quotes preserve ordinary spaces in trusted paths, but do
not escape arbitrary shell characters. Inspect the generated script; `sh -n` checks
syntax, not what a command will do.

### Parameter DSL

The same parameter DSL is used inside `<...>` and `::...::`:

```text
!(--/-i)input        required option: --input / -i
(--/-t)threads=8    option with inline default
(--/-v)verbose?     boolean flag
%(--/-x)internal=1   hidden option with default
$1                   positional argument
(@:)blast-step       block / slot argument
```

Common prefixes and suffixes:

- `!` marks a required argument.
- `%` marks a hidden argument, useful for internal defaults or non-user-facing settings.
- `?` marks a boolean flag. Present is truthy in argument binding; absent is
  empty or false-like. Do not rely on a fixed textual representation such as
  `true` or `false`.
- `=` sets a default value.
- `::$1::`, `::$2::` read positional arguments from user input.
- `--` can expand to a long option name, for example `(--/-)name` maps to `--name` and `-n`.
- `-` can expand to a short option name, for example `(--/-)threads` maps to `--threads` and `-t`.

Defaults can reference other parameters:

```taf
ARGS
<name>
  sample
<message>
  hello, ::name::
<command>
  --sample ::name:: --threads ::(--/-t)threads=4::

RUN
<shell>
echo "::message::"
echo "::command::"
```

Inside an `ARGS` body, `::name::`, `@name`, and `@{name}` can all reference another parameter. Prefer `::name::` for ordinary references, because it matches the parameter slot syntax used in `RUN` and allows TAFFISH to extract inner parameter specs from defaults.

`@name` and `@{name}` are default-expression syntax. They are best reserved for string composition, especially inside parameter DSL defaults:

```taf
ARGS
<name>
  sample

RUN
<shell>
echo ::(--/-p)prefix=out-@{name}::
```

Use `@{name}` when the reference is followed immediately by letters, numbers, `-`, or `_`, because it avoids boundary ambiguity.

### `@:` Block Parameters

`(@:)name` is an important part of TAFFISH's parameter system. It creates a named slot:

```taf
ARGS
<!(--/-q)query>
<(--/-d)db>
  nt
<(--/-of)outfmt>
  6

<(@:)blast-step>

RUN
<taffish>
[[taf: taf-blast-v2.17.0-r1 blastn -db ::db:: -query ::query:: -outfmt ::outfmt:: ::(@:)blast-step::]]
```

Here `blast-step` is not a plain string parameter. It is a named step parameter
slot. In formal flows, this slot should be empty by default: stable parameters
managed by the flow itself, such as `db`, `query`, and `outfmt`, are written
directly in the command body. `::(@:)blast-step::` appends native BLAST
arguments only when the user explicitly passes `@blast-step: ... @:`. This lets
developers:

- Expose domain-oriented parameters such as `query`, `db`, and `outfmt`.
- Keep flow-managed defaults separate from advanced user-supplied arguments.
- Keep the real `[[taf: ...]]` call clear and auditable.
- Preserve a per-step entry point for native low-level arguments.

At the command-line layer, `(@:)blast-step` corresponds to the `@blast-step:`
slot. Ordinary users usually do not need to pass slot blocks directly. App
authors mainly use them inside `.taf` files to provide an empty advanced append
slot for a real tool call.

In flow apps, each real analytical `[[taf: ...]]` call site should usually have
a descriptive `(@:)xxx-step` block, and the call site should include
`::(@:)xxx-step::`. This lets ordinary users work with flow-level domain
parameters while advanced users can pass native low-level tool arguments step by
step. `::(@:)xxx-step::` must expand to nothing by default and should not be
prefilled in source code, templates, shell variables, or helper scripts. A flow
should still run completely without any `@step:` arguments.

### Built-In Parameters

Built-in parameters include:

```text
::*USER*::
::*HOMEDIR*::
::*WORKDIR*::
::*LOADDIR*::
::*ARGV*::
::*CMD*::
::*CPUS*::
::*CONTAINER*::
```

Example:

```taf
<shell>
echo "user   : ::*USER*::"
echo "workdir: ::*WORKDIR*::"
echo "argv   : ::*ARGV*::"
```

The last line displays joined shell text; it does not preserve the original
argv boundaries. Ordinary placeholders also insert raw text, while a supplied
`@:` block encodes each token separately. Do not treat display text as safe
argument forwarding. See the [TAF Script Tutorial](taf-script-tutorial.en.md#wrapper-calls).

Starting with 0.13.2, `::*WORKDIR*::` and `::*LOADDIR*::` preserve native paths, including literal brackets. Check quoting in handwritten shell: an unquoted `sample[1]` can match `sample1`.

TAFFISH escaping is not general shell-style escaping. Only a few syntax characters are consumed by specific parsers.

At the `.taf` lexer layer, only these escapes are recognized:

```text
\:  -> :
\<  -> <
\#  -> #
\\  -> \
```

Other backslash sequences are preserved as text. For example, `\@` is not a `.taf` lexer escape. It is only interpreted as a literal `@` inside an `ARGS` default-expression context.

`ARGS` default expressions support these escapes:

```text
\@  -> @
\{  -> {
\}  -> }
\\  -> \
```

## Built-In Runtime Tags

Runtime tags are compile-time dispatch markers. They decide how the body below
the tag is emitted into shell. The examples in this section show the source
`.taf` code and the simplified shape of the generated shell. Real generated
output also includes comments, checks, temporary paths, and backend detection.

### `<shell>`

`<shell>` means the following body is shell code:

```taf
<shell>
echo "hello"
pwd
```

Compiled shape:

```sh
#!/bin/sh
echo "hello"
pwd
```

`<shell>` does not enter a container. It runs on the host shell, so host
commands, host `PATH`, and host working directory semantics apply.

### `<container:IMAGE>`

`<container:IMAGE>` runs the following shell code through an available container backend. The generic `container` backend chooses from `apptainer`, `podman`, or `docker` according to the environment.

```taf
<container:ghcr.io/taffish/fastqc:0.12.1-r1>
fastqc --version
```

Simplified compiled shape:

```sh
# choose a backend, for example podman
if ! podman image exists ghcr.io/taffish/fastqc:0.12.1-r1; then
  podman pull ghcr.io/taffish/fastqc:0.12.1-r1 >&2 || exit "$?"
fi
podman run --rm -i \
  -w "$PWD" \
  -v "$HOME:$HOME" \
  -v "$PWD:$PWD" \
  -e "HOME=$HOME" \
  -e "USER=$USER" \
  ghcr.io/taffish/fastqc:0.12.1-r1 \
  fastqc --version
```

The exact backend command differs between Docker, Podman, and Apptainer, but the
important model is the same:

- TAFFISH chooses a container backend.
- TAFFISH checks or pulls the image when needed. Automatic pulls send output to stderr. The script stops if the [pull fails](container-apps.en.md#image-pulls).
- TAFFISH sets the container working directory to the current TAFFISH workdir.
- TAFFISH mounts the home and working directories at the same paths. Version 0.13.2 quotes automatic mounts and the container working directory to preserve spaces and brackets.
- TAFFISH passes common environment variables such as `HOME` and `USER`.
- The command body is executed inside the container image.

Because the current workdir is mounted into the container at the same path, do
not run containerized taf apps from host paths that collide with important
container paths such as `/bin`, `/usr/bin`, `/usr/local/bin`, `/lib`, `/opt`, or
the directory where the wrapped tool is installed. A host bind mount can hide
the image's original directory at that path. For example, running a containerized
app while the host current directory is `/usr/bin` can hide the container's own
`/usr/bin`, making tools that are installed there appear to be missing. Run taf
apps from a project directory, data directory, or scratch directory instead.

You can also request a specific backend:

```taf
<docker:ghcr.io/taffish/fastqc:0.12.1-r1>
fastqc --version
```

In a FastQC wrapper project that uses the generic tag, choose a backend at runtime:

```sh
taf run --backend docker -- --version
```

`--backend` applies to tags whose candidates include `container`, including `<docker/container:...>`. Starting with 0.13.2, an explicit `taf run` choice reaches every automatically compiled inline Flow call. Tags listing only concrete backends still follow their declared order. See [backend selection](container-apps.en.md#backend-selection).

For installed `taf-*` commands or direct `taffish` compilation, use
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` to force generic
`<container:...>` tags at runtime:

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 [ARGS...]
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile [ARGS...]
```

This environment variable does not override explicit `<docker:...>`,
`<podman:...>`, or `<apptainer:...>` tags. When using `taf run`,
`--backend` has priority over `TAFFISH_CONTAINER_BACKEND`.

Put backend-specific app requirements after `$` in the tag.
Matching `@[target: args]` blocks contribute arguments in source order:

```taf
<container:ghcr.io/taffish/my-tool:1.0.0-r1$@[all: --network host][docker/podman: --security-opt=label=disable]>
my-tool --help
```

Targets can be `all`, `container` as an alias of `all`, `docker`, `podman`,
`apptainer`, or backend combinations such as `docker/podman`. These tag
arguments are for app implementation requirements. For example, if a wrapped app
requires GPU access to work correctly, the app should declare the backend-specific
GPU flags in `src/main.taf`:

```taf
<container:ghcr.io/taffish/my-gpu-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-gpu-tool --help
```

Local runtime policy belongs in environment variables instead:

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_APPTAINER_RUN_ARGS="--bind /scratch:/scratch" taf-my-tool ...
```

These variables are for single-run, machine, cluster, platform, or site policy.
They append backend-specific runtime arguments without changing the app source.

If the project declares an image and Dockerfile, build and test the local image with the same backend. The examples assume the wrapper forwards `--help`:

```sh
taf build --image --backend docker
taf run --backend docker -- --help
```

Use the options or environment variables above for a local image in one engine's store.
Pin the backend in source only if the app actually requires that backend:

```taf
<taf-app:podman:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --help
```

### `<taffish>`

`<taffish>` is commonly used in flow apps. It allows shell code to embed other taf apps:

```taf
<taffish>
[[taf: taf-fastqc-v0.12.1-r1 fastqc sample.fq]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc .]]
```

Embedding syntax:

```text
[[taf: taf-command args...]]
```

When a generated flow runs, it compiles the child commands before executing the
block body. Compiling the parent alone does not run the analysis. Each inline call
stays on one line; delimiters must come from the source, not substituted values.
Put pipes and redirections outside `]]`. This parsing rule does not escape shell text.

In formal flows, `[[taf: ...]]` should appear at the code location where the
tool is really executed. Do not collect all taf dependencies in a dummy block or
`if false` section at the top and then run them indirectly through variables,
bare wrappers, or generated scripts. Apart from a small amount of
shell/coreutils usage, non-shell-native bioinformatics, statistical, plotting,
database, and model-related commands should be called through explicit
versioned taf apps.

A child command can compile successfully and still fail at runtime. The simplified script below keeps the parent flow’s `|| exit 1` so MultiQC runs only if FastQC succeeds.

```sh
taffish_tmpdir=$(mktemp -d) || exit 1
taf-fastqc-v0.12.1-r1 --compile fastqc sample.fq > "$taffish_tmpdir/step-1.sh" || exit 1
taf-multiqc-v1.35-r2 --compile multiqc . > "$taffish_tmpdir/step-2.sh" || exit 1
chmod +x "$taffish_tmpdir"/step-*.sh || exit 1
"$taffish_tmpdir/step-1.sh" || exit 1
"$taffish_tmpdir/step-2.sh"
```

To print a literal `[[taf: ...]]` inside a `<taffish>` block, escape the bracket with `\[` or `\]`:

```taf
<taffish>
echo \[[taf: taf-example arg]]
```

### `<taf-app:...>`

`<taf-app:...>` is a common top-level tag in tool projects. The example generated by `taf new my-tool --tool` uses it.

Example containerized tool app:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --input "::!(--/-i)input::" --output "::!(--/-o)output::"
```

The built command compiles the `.taf` file into shell and runs it. Users see an ordinary command, while the internals are still compiled and dispatched by TAFFISH.

For a shell tool app:

```taf
<taf-app:shell>
my-tool ::*ARGV*::
```

Compiled shape when the user runs `taf-my-tool -- --alpha 1`:

```sh
#!/bin/sh
my-tool --alpha 1
```

For a containerized tool app:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

Compiled shape when the user runs `taf-my-tool -- --alpha 1`:

```sh
#!/bin/sh
# choose/pull/run container as described above
podman run --rm -i \
  -w "$PWD" \
  -v "$HOME:$HOME" \
  -v "$PWD:$PWD" \
  ghcr.io/taffish/my-tool:0.1.0-r1 \
  my-tool --alpha 1
```

The built launcher handles `--help`, `--version` and `--compile`. It consumes a leading `--` only on a direct run. Omit that separator after `--compile`, in inline calls and in raw MCP `args`. See [four ways to pass the same command](taf-script-tutorial.en.md#wrapper-calls).
Then `<taf-app:...>` inspects the first argument.
If it is nonempty after trimming spaces and tabs and does not start with `-`, the
block body is replaced by all arguments joined with spaces. For example,
`taf-my-tool helper --help` runs `helper` in the same environment. Setting
`command_mode = false` does not disable this behavior. Both `::*ARGV*::` and
command mode join shell text, so a child can lose boundaries preserved by a parent block.

## The `taf` CLI

`taf` is the developer and package-management CLI. Its commands fall into three groups.

### Project Commands

Choose the scaffold you need. Flow is the default. Omit `--docker` for a tool without a Dockerfile:

```sh
taf new my-flow --flow
taf new my-tool --tool --docker
```

In a project that implements `--input`, these steps check the project, print the shell
script, run it and build a launcher, respectively:

```sh
taf check
taf compile -- --input sample.fa
taf run -- --input sample.fa
taf build
```

`taf run` uses the working tree. The launcher at `target/<command>-v<version>-r<release>`
uses a frozen snapshot of source and documentation. Rebuild after changes. By default
`taf build` does not build an image. See [Recommended Development Workflow](#recommended-development-workflow).

Starting with 0.13.2, TAFFISH writes run scripts and launchers as UTF-8. `taf run` passes nonterminal stdin, stdout and stderr through byte for byte, without transcoding piped data. Terminal input still reads as EOF. Each closed stream uses `/dev/null` independently: closed input reads as EOF and closed output is discarded.

### Hub Commands

Refresh your personal index, then query the local cache. Skip the last line if FastQC `0.12.1-r1` is already installed in your user scope.

```sh
taf update
taf search fastqc
taf list --online
taf info fastqc 0.12.1
taf install --dry-run fastqc 0.12.1-r1
```

If you only know the task, try a [keyword search](taffish-hub.en.md#local-search).
Since 0.13.1, `taf search` also checks metadata from the recommended release.
Matches and their order may change. For scripts that need a specific release,
check `version_id` in [`taf info --compact --json`](index-json-spec.en.md#compact-query)
and pass the returned `selector` to select it again. For example, use `vv1.0-r1` for the full ID `v1.0-r1` because the selector strips one leading lowercase `v`.

Without a version, the package recommendation or command default applies.
`taf info` and ordinary indexed `taf install` also accept an upstream version.
They match its exact spelling and select the highest numeric packaging revision
among all matching indexed versions, including prereleases (`r10` beats `r2`).
No match is an error. Pin a revision with `0.12.1-r1` or `taf-fastqc-v0.12.1-r1`.
Batch installs check all direct targets first. A later download or build failure
may leave earlier successful installs in place.

If you use a system-wide Core installation with Apptainer, run `taf doctor --init --user` under your own account before first use to create the personal cache directory.

The first command installs the app and requires Git. Skip it if that version is already
installed. The last three commands show the package version, preview the generated shell
and run FastQC to report its upstream version. Only the last starts the tool. It needs
a container backend and may download an image on first use.

```sh
taf install fastqc 0.12.1-r1
taf list
taf which taf-fastqc-v0.12.1-r1
taf-fastqc-v0.12.1-r1 --version
taf-fastqc-v0.12.1-r1 --compile --version
taf-fastqc-v0.12.1-r1 -- --version
```

An alias such as `taf-fastqc` points to the highest installed version in the same
scope and command directory, not necessarily the index recommendation. Use
`taf install --from /path/to/my-tool` to install a private working tree without an
index update or automatic dependency installation. Public index upgrades do not
silently replace private installs.

For maintenance, run `taf update` in the original scope, then inspect or preview as needed:

```sh
taf outdated --json
taf upgrade
taf upgrade --interfaces --all-installed
taf install --all-installed --repair
taf prune
taf uninstall --dry-run fastqc 0.12.1-r1
```

- `taf update` fetches the index and checks the optional Catalog v2 manifest. It does not download all descriptions or change installed apps. Watch for manifest warnings even when the index update succeeds.
- The index selects a bundled file, an on-demand archive or no recommendation for the exact package version. Rejected help does not undo a successful app install. `taf outdated --json` reports software and help separately. With `--yes`, `--interfaces` updates only the [app descriptions](app-interfaces.en.md), without rebuilding apps.
- `taf install --all`, `taf upgrade`, `taf install --all-installed --repair` and `taf prune` preview by default; add `--yes` to apply. Upgrades do not automatically downgrade. Pruning removes only reliably older versions with a verified, installed target from the same source. Repair may rebuild an app.
- Individual installs, single-version repairs and uninstalls require `--dry-run` to preview. Use full IDs when specifying versions for repairs, removal or local lookup. See the [Hub guide](taffish-hub.en.md).

### System Commands

```sh
taf doctor
taf config
taf history
```

`taf doctor` diagnoses the environment; only `--init` creates missing directories.
`taf doctor index` and `taf doctor hub` inspect the index and installations offline.
`taf config language en` sets the display language. Use `auto` to follow the locale
with English as fallback. JSON and MCP fields are not translated.

Even for system apps, history defaults to `logs/history.jsonl` in the user data
directory. `taf history --path` shows only this file. A nonempty `TAF_HISTORY_FILE`
redirects launcher writes only; it does not affect what `taf history` reads or `--clear` clears.

Current writers and the clear operation use the adjacent `.lock` file for each history
file. Only history operations are locked; tools can run in parallel. After five seconds
waiting for the lock, a writer skips the record without changing the tool's exit code.
Launchers write asynchronously by default. `TAF_HISTORY_MODE=sync` waits for the write
attempt. Older launchers keep their original behavior. Before upgrading or rolling back,
stop all writers including background processes and check every actual file and adjacent
lock. Do not delete locks on timeout. See the [migration checks](quick-start.en.md#migration).

## MCP / AI Integration

The [bundled Skill](agent-skill.en.md) helps an assistant consult public information
and organize records you supply without registering MCP. The installer does not rewrite
client MCP settings. For local inspection, verify the connection the assistant actually
uses. For clients that support `mcpServers`, replace `command` in this read-only example with the trusted absolute path.

```json
{
  "mcpServers": {
    "taffish": {
      "command": "/absolute/path/taffish-mcp",
      "env": {"TAFFISH_MCP_MODE": "readonly"}
    }
  }
}
```

Check the mode and tools with `taffish_get_version` and `tools/list`. Read-only connections
can still read local data. For example, `taffish_list_history` reads only the current user’s history. Obtain permission before reading it and check paths and arguments for sensitive information before sharing them.

If `taffish_search_apps` declares support for `compact`, request short pages from
the local index. After finding a candidate, check its installed version and scope.
Use `taffish_get_app_interface` to look up individual parameters for that release.
Read the full rules before assessing combinations and risks, then preview with
`taffish_plan_invocation`. A preview, eligibility,
approval and an actual run are separate states.

- `readonly` allows queries, compilation and previews. Management writes and execution are disabled.
- `classic` is the default. It allows authorized project and installation changes but disables execution.
- `execute` disables management writes. With the built-in runner, isolated permissions and local images configured,
  only eligible frozen plans can be submitted for review. The user must review and approve in an independent
  terminal; the assistant must not approve. Controlled runs support local Docker or Linux Podman, not Apptainer or nested apps.

MCP does not expose arbitrary host shell access, direct `taf run` or publishing.
See the [MCP guide](taffish-mcp.en.md) and [client setup](mcp-clients.en.md).

## Runtime Config And Mirrors

`taf` provides runtime configuration for mirror and custom source support. The
default config paths are:

```text
user   = ~/.local/share/taffish/config.toml
system = /opt/taffish/config.toml
```

Inspect the effective config:

```sh
taf config --user
taf config path --user
```

The GitHub installer uses built-in defaults or existing settings. By default, the Gitee installer creates a `china` profile if the file is missing. Switching download sites preserves your existing settings. Keeping a valid file can yield `config=skipped`. For `config=warning`, check the path and configuration first. Run the next command only if the path shown above has no file and you want an explicit GitHub profile.

```sh
taf config init --user --github
```

Alternatively, select the China mirror for a new configuration. Inspect and back up any existing settings before replacing them:

```sh
taf config init --user --china
taf update --user
```

The China profile is a simple template:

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

`[index].url` controls the default index used by `taf update`.
`[[source.rewrite]]` rewrites canonical app repository URLs when `taf install`
clones apps. Users or maintainers can adapt the same mechanism for internal Git
services, as long as the mirror provides compatible repositories, tags, and the
same TAFFISH index schema.

## Open Source And Source Builds

The Common Lisp implementation is published in
[taffish/taffish](https://github.com/taffish/taffish) under Apache License 2.0.

The source repository builds three command-line entry points:

```text
taf
taffish
taffish-mcp
```

Source builds are mainly for contributors, maintainers, packagers, and users
who need to inspect or modify the implementation. Most users should still use
the prebuilt binaries installed by the standard installer.

Useful source-side documents:

- [Build From Source](https://github.com/taffish/taffish/blob/main/docs/dev/en/build-from-source.md)
- [Source-tree Developer Docs](https://github.com/taffish/taffish/tree/main/docs/dev/en)
- [Contributing](https://github.com/taffish/taffish/blob/main/CONTRIBUTING.md)
- [Security Policy](https://github.com/taffish/taffish/blob/main/SECURITY.md)

The 0.13.2 source includes Han Lisp 0.5.1. Prebuilt commands need no separate
Han installation. The macOS release build uses SBCL without core compression;
a regular Homebrew SBCL build may still need `zstd`. Linux x86-64 release builds
use LispWorks under separate runtime terms. In addition to glibc 2.17 or later,
check kernel and host policy support for `getrandom`, sealed `memfd_create`
and access to `/proc/self/fd`.

Source development requires a Lisp implementation and its dependencies.
Building on x86-64 Linux also requires a C11 compiler named `cc` and system
development headers. CCL and ECL remain development options; macOS CCL still
has an intermittent native crash. Read the build guide for the selected source
version. Han uses the MIT license; other bundled components retain their own licenses.

## TAFFISH App Project Structure

In 0.13.2, `taf new my-tool --tool` creates this basic layout.

```text
my-tool/
  taffish.toml
  src/main.taf
  docs/help.md
  docs/interface.cwl
  target/.gitkeep
  README.md
  LICENSE
  .gitignore
  release.md
```

`docs/help.md` supplies terminal help for the launcher. `docs/interface.cwl` is a separate
English `help-v1` template. Git ignores the local draft `release.md`. Track only the
placeholder under `target/`, not launchers or frozen snapshots. `--docker` also generates
`docker/Dockerfile` and `.github/workflows/build-image.yml`; `--no-actions` omits only the latter.

Example tool metadata (`taffish.toml`):

```toml
[package]
name = "my-tool"
kind = "tool"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/my-tool"

[command]
name = "taf-my-tool"

[runtime]
pipe = true
command_mode = true
```

Flow example (a separate project):

```toml
[package]
name = "my-flow"
kind = "flow"
version = "0.1.0"
release = 1
license = "Apache-2.0"
main = "src/main.taf"

[repository]
url = "https://github.com/taffish/my-flow"

[command]
name = "taf-my-flow"

[runtime]
pipe = false
command_mode = false
```

For a containerized tool, check the image and [smoke tests](container-apps.en.md).
The image tag must match the package version exactly. A local build does not iterate
over platforms automatically; the release workflow must verify all declared platforms.

```toml
[container]
image = "ghcr.io/taffish/my-tool:0.1.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"

[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

For containerized apps, `[smoke]` is part of the publishable metadata. `taf
check` validates it and rejects default `TODO` placeholders, while Hub/index
automation runs the actual smoke checks for new versions after the image is
available.

For flow dependencies:

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

If the same flow requires multiple versions of one dependency, use an array, as in this hypothetical aligner example:

```toml
[dependencies]
taf-aligner = ["1.0.0-r1", "1.0.0-r2"]
```

Both versions are required. Building a Flow launcher [synchronizes dependencies](flow-dependencies.en.md#dependency-sync) before checking the cache. When commands and versions match, the file stays untouched. Otherwise the build regenerates `[dependencies]` and atomically replaces the UTF-8 manifest, possibly removing comments in that section.
If a version contains `-v`, declare a unique match first. See [Flow and dependencies](flow-dependencies.en.md).

Optional `[upstream]` describes the original software, distinct from the wrapper's
`[repository]` and `[package].license`. This is a fictional example. Verify the
repository, version, license and citations against the actual upstream release.

```toml
[upstream]
name = "Example Tool"
type = "github"
url = "https://github.com/example/example-tool"
repository = "example/example-tool"
version = "0.1.0"
license = "MIT"
```

## Recommended Development Workflow

This fictional project needs your own repository and image for real use. See the
[app developer guide](app-developer-guide.en.md) and [metadata specification](taffish-toml-spec.en.md).

```sh
taf new my-tool --tool --docker
cd my-tool
```

Edit:

```text
taffish.toml
src/main.taf
docs/help.md
docs/interface.cwl
README.md
LICENSE
release.md
docker/Dockerfile
```

Replace the default `[smoke]` placeholders first. For the example below, configure the wrapper to forward arguments to a tool that accepts `--help`. Validate the project locally:

```sh
taf check
```

`taf check` validates the smoke metadata, not the outcome of the smoke commands.

This `--docker` project declares both an image and a Dockerfile. Build the image using the same backend you will run it with. If you [reuse an existing image](container-apps.en.md#local-testing) without a Dockerfile, skip this command and use the existing image for the test:

```sh
taf build --image --backend docker
```

Run locally:

```sh
taf run --backend docker -- --help
```

Build the command wrapper:

```sh
taf build
```

For projects with a Dockerfile, you can build both at once instead of running the two build commands separately:

```sh
taf build --all --backend docker
```

Test the versioned launcher, including its help, arguments and outputs. `taf check`
accepts legacy projects without descriptions and valid templates. Even a tag-only
`taf publish` or a preview requires a valid `ready` description, and the actual release
commit must include it. Use English UTF-8 JSON, the exact `help-v1` profile and the full
identity including `-rN`. Start each package version at description revision 1.
Declared partial coverage is allowed. See [App Interface](app-interfaces.en.md).

Inside another Git repository, give the app its own worktree rooted at the directory
containing `taffish.toml` before publication. `--release` uses the first line of `release.md`
for the commit summary and the full file for release notes. Publishing uses source by
default; `--build` is optional. This preview checks Git and remote state without building or publishing:

```sh
taf publish --release --build --dry-run
```

For a prerelease, a maintenance release that leaves Latest unchanged, or a tag
without a GitHub Release, choose the appropriate options before the preview.
Only replace `--dry-run` with `--yes` after confirmation. See the [App developer guide](app-developer-guide.en.md).

Publishing a tag such as `v0.1.0-r1` does not by itself make the version
installable from the Hub. Once the index accepts it, users can run
`taf update` and install that exact version.

## Tool Versus Flow

### Tool App

A tool app usually wraps one upstream tool. It often:

- Uses `<taf-app:shell>` or `<taf-app:container:...>`.
- Uses `runtime.pipe = true`.
- Uses `runtime.command_mode = true`.
- Exposes a command that behaves like a normal command-line tool.

### Flow App

A flow app combines multiple taf apps into an analysis workflow. It usually:

- Uses `<taffish>`.
- Calls other apps with `[[taf: ...]]`.
- Declares dependencies in `[dependencies]`. See the [flow developer guide](taf-flow-developer-guide.en.md) for mapping public slots to child tools.
- Uses `runtime.pipe = false`.
- Uses `runtime.command_mode = false`.

## Current Boundaries

Current practical boundaries:

- TAFFISH is not a general-purpose programming language; it is an app description language that compiles to shell.
- TAFFISH does not directly replace Docker, Podman, or Apptainer; it selects and calls them as container backends.
- The official Hub currently publishes through the `taffish` GitHub organization and is not an open self-service publishing platform.
- Container image builds are handled by each app repository's GitHub Actions workflow, not by `taffish-index`.
- Runtime mirror config can rewrite index and app repository access, but it does not automatically mirror container registries.
- The public `taffish` repository is now the open-source local CLI/compiler repository, while this documentation repository remains focused on user, app-author, Hub, and index material.
