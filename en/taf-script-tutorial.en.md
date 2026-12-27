# TAF Script Tutorial

[English](taf-script-tutorial.en.md) | [中文](../zh/taf-script-tutorial.cn.md)

Start with a two-line script and inspect the shell that TAFFISH generates. You only need the `taffish` compiler for the first examples. Use the [diagnostic exercise](#diagnose) to fix a missing argument before you run anything.

## Table Of Contents

- [Mental Model](#mental-model)
- [A Minimal Script](#a-minimal-script)
- [`ARGS` And `RUN`](#args-and-run)
- [Required Parameters](#required-parameters)
- [Defaults And Flags](#defaults-and-flags)
- [Positional Parameters](#positional-parameters)
- [Parameter References](#parameter-references)
- [Block Parameters](#block-parameters)
- [Built-In Parameters](#built-in-parameters)
- [Container Tags](#container-tags)
- [Tool App Wrapper: Terminal, Flow And MCP](#wrapper-calls)
- [Flow App With Dependencies](#flow-app-with-dependencies)
- [Help Text](#help-text)
- [Check, Run, Build](#check-run-build)
- [Common Patterns](#common-patterns)

## Mental Model

A `.taf` file is close to shell, but with a small amount of extra structure:

- `ARGS` declares user-facing parameters.
- `RUN` contains shell-like commands.
- `::name::` inserts a resolved parameter.
- `<container:...>` runs commands through a container backend.
- `<taffish>` lets a flow call other TAFFISH apps with `[[taf: ...]]`.

TAFFISH compiles this into shell. `taf run` runs the compiled shell. `taf build`
freezes the project into a versioned command wrapper.

## A Minimal Script

Create `hello.taf`:

```taf
<shell>
echo "hello from TAFFISH"
```

Compile it:

```sh
taffish hello.taf
```

To run this script in a project, put it in the file named by `[package].main` (by default `src/main.taf`) and run the following command.

```sh
taf run
```

If the first effective line is a subtag such as `<shell>`, TAFFISH inserts
`RUN` automatically.

## `ARGS` And `RUN`

Define parameters in `ARGS` and reference them in `RUN`. Put `RUN` and `<shell>` on separate lines. Omit closing tags.

```taf
ARGS
<(--/-n)name>
  world

RUN
<shell>
echo "hello, ::name::"
```

Save as `greeting.taf`. Preview the generated `echo "hello, Alice"`. If this is your project entry point, use `taf run -- --name Alice` to run it.

```sh
taffish greeting.taf --name Alice
```

The text under `<(--/-n)name>` is the default value. User input overrides it.

## Required Parameters

Prefix a parameter with `!` to make it required:

```taf
ARGS
<!(--/-i)input>
<(--/-o)output>
  result.txt

RUN
<shell>
my-tool --input ::input:: --output ::output::
```

This declares:

```text
--input / -i     required
--output / -o    optional, default result.txt
```

## Defaults And Flags

Give `threads` a default of 4 in `ARGS` and declare the `verbose` flag with `?` where you use it.

```taf
ARGS
<(--/-t)threads>
  4

RUN
<shell>
echo "threads: ::threads::"
echo "verbose: ::(--/-v)verbose?::"
```

Compile twice, adding `--verbose` on the second pass. Compare the generated `echo` lines. The flag expands to an empty value when omitted and a nonempty value when supplied. A branch can test whether the value is empty.

## Positional Parameters

Use `::$1::` and `::$2::` for required positional inputs. A bare `$1` belongs to the generated shell. Number positions consecutively from 1 or 0. With `::$0::` present, it takes the first value and `::$1::` takes the second.

```taf
RUN
<shell>
echo "input: ::$1::"
echo "output: ::$2::"
```

<a id="diagnose"></a>

### Diagnose a missing argument

Save the four lines above as `positions.taf`. Supply just the input name to reproduce the error.

```sh
taffish positions.taf "one file"
```

TAFFISH 0.13.2 reports the missing `$2` at line 4, column 15, the start of `::$2::`. Keep the placeholder and supply the output name as a second argument.

```sh
taffish positions.taf "one file" "two files"
```

Check that the generated shell contains `echo "output: two files"`. The quotes in the source keep the spaces in each name. Scalar values are inserted as shell text, so check other special characters separately. Both commands only compile the example.

Positional parameters need no `ARGS` declarations and have no defaults. Use a named option if the output filename needs a default.

```taf
ARGS
<(--/-o)output>
  result.txt

RUN
<shell>
echo "input: ::$1::"
echo "output: ::output::"
```

For public app commands, named options are usually clearer than positional
arguments, but positional arguments are useful for small wrappers.

## Parameter References

Inside `RUN`, use `::name::`:

```taf
<shell>
echo "::(--/-s)sample=demo::"
```

Inside `ARGS` default bodies, prefer `::name::` for ordinary references:

```taf
ARGS
<sample>
  SRR000001
<prefix>
  out/::sample::

RUN
<shell>
echo "::prefix::"
```

With the default values, the script prints `out/SRR000001`.

`@name` and `@{name}` also work in default expressions. Use `@{name}` when a
reference is adjacent to letters, numbers, `_`, or `-`:

```taf
ARGS
<sample>
  demo
<prefix>
  out-@{sample}

RUN
<shell>
echo "::prefix::"
```

With the default values, the script prints `out-demo`.

Only documented escape forms are interpreted by TAFFISH. Most backslash
sequences are preserved as ordinary text.

## Block Parameters

`(@:)name` creates a block parameter. In formal flows, it is best used as an
empty append-only argument slot for one real analytical step:

```taf
ARGS
<!(--/-q)query>
<(--/-d)db>
  nt
<(--/-f)outfmt>
  6

<(@:)blast-step>

RUN
<taffish>
[[taf: taf-blast-v2.17.0-r1 blastn -query ::query:: -db ::db:: -outfmt ::outfmt:: ::(@:)blast-step::]]
```

This keeps the main flow readable: `query`, `db`, and `outfmt` are stable
flow-managed parameters, while `::(@:)blast-step::` expands to nothing by
default and appends native BLAST arguments only when the user explicitly passes
`@blast-step: ... @:`.

## Built-In Parameters

Common built-ins:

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

A thin tool wrapper often inserts the original arguments as **shell text**:

```taf
<taf-app:container:ghcr.io/taffish/augustus:3.5.0-r1>
augustus ::*ARGV*::
```

Do not treat every substitution as an argv array. A scalar such as `::input::` inserts raw text. A supplied block such as `::(@:)step::` encodes each token separately: use it **without outer quotes** at an argument-list position. In contrast, `::*ARGV*::` and automatic `<taf-app:...>` command mode join tokens with spaces. Quoting a filename in the caller does not guarantee its boundary survives this later shell parse.

For a shell-only exercise, put `set -- ::(@:)step::` and then `printf 'argc=%s\n' "$#"` in a block that declares `<(@:)step>`. Passing `@step: 'sample A.fa' ''` yields two arguments, not three or one. Test real wrappers with spaces, empty strings and literal shell characters; a child that rebuilds shell text can lose boundaries the parent preserved. Never use `eval` to recover them.

## Container Tags

Generic container backend:

```taf
<container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --help
```

App-level container wrapper:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

At compile time, a generic container tag becomes a backend command such as
Docker, Podman, or Apptainer. For example, passing `--help` to the tool (illustrative image, simplified Podman command):

```sh
podman run --rm -i \
  -w "$PWD" \
  -v "$HOME:$HOME" \
  -v "$PWD:$PWD" \
  ghcr.io/taffish/my-tool:0.1.0-r1 \
  my-tool --help
```

This automatic working-directory mount is why local input and output paths work.
It also means you should run containerized apps from project or data
directories, not from host system directories such as `/usr/bin`, because the
mount can hide the image's own `/usr/bin`.

If the main file uses `my-tool ::*ARGV*::` as above and the image is available, choose one backend to run upstream help:

```sh
taf run --backend docker -- --help
taf run --backend podman -- --help
taf run --backend apptainer -- --help
```

For installed `taf-*` commands or direct `taffish` compilation, use
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` to force generic
`<container:...>` tags at runtime:

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile --help
```

This setting only applies to tags whose candidates include `container`. For mixed tags and nested Flows, see [backend selection](container-apps.en.md#backend-selection).

For app-specific backend runtime requirements, use structured container
arguments:

```taf
<taf-app:container:ghcr.io/taffish/my-gpu-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-gpu-tool ::*ARGV*::
```

Use this when the app implementation itself needs those flags. Use
`TAFFISH_DOCKER_RUN_ARGS`, `TAFFISH_PODMAN_RUN_ARGS`, or
`TAFFISH_APPTAINER_RUN_ARGS` for local one-off policy, such as forcing
`--platform linux/amd64` on one machine.

To build just the image with `taf build --image`, declare both `image` and `dockerfile` in `[container]`. The Dockerfile must exist in the project. Choose one backend:

```sh
taf build --image --backend docker
taf build --image --backend podman
```

Use the same backend to run the locally built image. To reuse an existing image, `taf new my-tool --tool --image ghcr.io/taffish/my-tool:0.1.0-r1` creates a project without a Dockerfile. Check that the backend can access the image and use plain `taf build` for the launcher.

<a id="wrapper-calls"></a>

## Tool App Wrapper

Use `taf which taf-my-tool` to locate the installed launcher and read its `--help`. Suppose `taf-my-tool` selects the example version `taf-my-tool-v0.1.0-r1`, which runs `my-tool` by default:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

**Who handles the options?** On a direct run, a leading `--` ends launcher options. It does not force the default program. If the first remaining argument is nonempty after trimming spaces and tabs and does not start with `-`, `<taf-app:...>` joins all arguments into a command that replaces the default body.

| Terminal input | Behavior in this example |
| --- | --- |
| `taf-my-tool --version` | Show the package version. |
| `taf-my-tool -- --version` | Use the default body to run `my-tool --version`. |
| `taf-my-tool -- my-tool report` | Run `my-tool report`. The launcher separator is optional here. |
| `taf-my-tool -- report` | Try to run a program named `report`. Name the program before a subcommand or positional input. |
| `taf-my-tool helper-command --help` | Call the separate `helper-command` program in the same image. |

**Move the same command to a Flow or MCP.** Suppose `my-tool report` accepts a title and should receive `A (B)` as one value. These examples assume this simple wrapper joins arguments into shell text.

| Entry point | Input |
| --- | --- |
| Terminal preview | `taf-my-tool --compile my-tool report --title "'A (B)'"` |
| Flow `<taffish>` block | `[[taf: taf-my-tool-v0.1.0-r1 my-tool report --title "'A (B)'" ]]` |
| Raw MCP preview with `taffish_compile_app_invocation` | Set `target` to `taf-my-tool-v0.1.0-r1` and `args` to `["my-tool","report","--title","'A (B)'"]`. |
| MCP planning with `taffish_plan_invocation` | If the interface declares this field and encoding, supply the original value in `values`: `{"title":"A (B)"}`. |

Inline calls add `--compile` automatically. Omit the launcher’s `--` inside the call, after `--compile` and in MCP `args`. For example, `taf-my-tool --compile -- my-tool report` generates `my-tool -- my-tool report`. Keep any `--` the upstream tool itself needs in its original position, as in `my-tool report -- x`. In the project command `taf compile -- ...`, `taf` handles the `--` separator.

The calling shell removes the outer double quotes. The single quotes survive in `my-tool report --title 'A (B)'` so the next shell reads one title. Writing only `"A (B)"` loses that protection: parentheses can cause a syntax error and spaces can silently split arguments. Do not add those extra quotes to ordinary argv or individually encoded block arguments. Check apostrophes, variables and command substitutions separately.

A preview neither validates upstream options nor runs the tool. Check the count, order and values at the receiving end. A semicolon can switch a command to a heredoc. Even if the outer script passes `sh -n`, check the actual body passed to Bash after host expansion with `bash -n`. Prefer a reviewed script for complex expressions. When a container runs a simple command directly, it may treat a shell builtin such as `exec` as an executable name.

## Flow App With Dependencies

A flow app calls exact app versions:

```taf
ARGS
<!(--/-i)input>
<(--/-o)outdir>
  qc

RUN
<taffish>
mkdir -p ::outdir:: || exit 1
[[taf: taf-fastqc-v0.12.1-r1 fastqc ::input:: --outdir ::outdir::]] || exit 1
[[taf: taf-multiqc-v1.35-r2 multiqc --outdir ::outdir::/multiqc ::outdir::]]
```

This example assumes simple paths. Put `|| exit 1` outside `]]` so the parent flow stops if FastQC fails. The directory creation has the same check. As the last step, MultiQC supplies the flow’s exit status.

Declare both dependencies in `taffish.toml`.

```toml
[dependencies]
taf-fastqc = "0.12.1-r1"
taf-multiqc = "1.35-r2"
```

If a flow requires multiple versions of the same app:

```toml
[dependencies]
taf-x = ["0.1.0-r1", "0.1.0-r2"]
```

Every version listed in the array is required.

**Try a pipeline separately.** Save this example as `pipeline.taf`. Both launchers are placeholders for a compile preview. Keep each inline call on one line and place pipes and redirections outside the calls.

```taf
RUN
<taffish>
[[taf: taf-one-v1.0.0-r1 ]] < "::$1::" | [[taf: taf-two-v2.0.0-r1 ]] > "::$2::"
```

```sh
taffish pipeline.taf "one file" "two files"
```

Read the final line of the generated script. The first step reads from `"one file"` and the second sends its output to `"two files"`. Adding `< other` after the second call changes its input to `other`. A compile preview shows how the shell is written. Check dependencies and the risk of overwriting files before running. See [Inspect steps with MCP](flow-dependencies.en.md#inspect-steps-with-mcp).

## Help Text

Write `docs/help.md` as plain text that reads well without Markdown rendering. After a build, the launcher’s `--help` prints this file from the snapshot without running the upstream program. `taf run --help` shows how to use `taf run` itself.

## Check, Run, Build

The examples below use a `my-tool` project (`0.1.0-r1`). Substitute a real image and command, replace the sample `echo` in the main file with the thin wrapper above, and fill in `[smoke]`. From the project root, check the project and build the launcher:

```sh
taf check
taf build
```

`taf build` neither builds an image nor installs a command. If the project declares an image and Dockerfile and you want to build the image too, replace the second line with `taf build --all --backend docker`. The launcher and its frozen snapshot are under:

```text
target/taf-my-tool-v0.1.0-r1
target/.taf-my-tool-v0.1.0-r1/
```

Rerun `taf build` after editing the main file or help so the launcher picks up the changes.

## Common Patterns

**Forward upstream options.** Keep the thin wrapper from above:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

The first line displays wrapper help. The second only previews the shell generated with `--help`. Once Docker and the image are available to you, the last two lines run `my-tool --help` from the working project and the frozen snapshot, respectively.

```sh
target/taf-my-tool-v0.1.0-r1 --help
target/taf-my-tool-v0.1.0-r1 --compile --help
taf run --backend docker -- --help
TAFFISH_CONTAINER_BACKEND=docker target/taf-my-tool-v0.1.0-r1 -- --help
```

**Expose a fixed set of options.** Replace the main file with the following script. It requires `--input` and no longer forwards `::*ARGV*::`. The `--` separator only passes the remaining arguments to the script. Passing `-- --help` alone neither supplies the required input nor displays upstream help.

```taf
ARGS
<!(--/-i)input>
<(--/-o)output>
  result.txt
<(--/-t)threads>
  4

RUN
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --input ::input:: --output ::output:: --threads ::threads::
```

Preview the working project, rebuild and compare the launcher’s preview. Both should include `--output result.txt --threads 4`:

```sh
taf check
taf compile -- --input sample.fa
taf build
target/taf-my-tool-v0.1.0-r1 --compile --input sample.fa
```

Prepare `sample.fa` and make sure `result.txt` and `another.txt` will not overwrite existing files. Then try both ways of running the app:

```sh
taf run --backend docker -- --input sample.fa
TAFFISH_CONTAINER_BACKEND=docker target/taf-my-tool-v0.1.0-r1 -- --input sample.fa --output another.txt
```
