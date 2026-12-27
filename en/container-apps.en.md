# Containerized App Best Practices

[English](container-apps.en.md) | [中文](../zh/container-apps.cn.md)

Containerized apps are the recommended way to package tools with complex system dependencies, compiled binaries, or bioinformatics runtime environments. In TAFFISH, the app repository owns the Dockerfile and image build workflow. TAFFISH Hub only indexes metadata and releases.

This is the focused container practice guide. Exact field semantics live in the
[`taffish.toml` Specification](taffish-toml-spec.en.md). The end-to-end app
lifecycle lives in the [TAFFISH App Developer Guide](app-developer-guide.en.md).
Official Hub final review checklists live in the
[Official taf-app Curation Guide](taf-app-curation-guide.en.md).

## Table Of Contents

- [When To Use Containers](#when-to-use-containers)
- [Project Structure](#project-structure)
- [Image Naming And Tags](#image-naming-and-tags)
- [`taffish.toml`](#taffishtoml)
- [`src/main.taf`](#srcmaintaf)
- [Smoke Metadata](#smoke-metadata)
- [Runtime Mounts And Working Directory](#runtime-mounts-and-working-directory) · [Image Pulls](#image-pulls)
- [Dockerfile Advice](#dockerfile-advice)
- [Multi-Stage Builds](#multi-stage-builds)
- [APT Hygiene](#apt-hygiene)
- [Environment Variables](#environment-variables)
- [GitHub Actions](#github-actions)
- [GHCR Visibility](#ghcr-visibility)
- [Local Testing](#local-testing) · [Choose A Backend](#backend-selection)
- [Common Issues](#common-issues)

## When To Use Containers

Use a container when:

- The upstream tool needs many system packages.
- The tool needs compilation.
- Runtime behavior depends on a specific Linux distribution.
- The tool is difficult to install reproducibly on user machines.
- You want users to run one stable taf command without managing the tool environment.

Avoid containers when:

- The app is a pure flow that only calls other taf apps.
- The tool is already a small portable script.
- The wrapper only needs shell features available on ordinary systems.

## Project Structure

This excerpt shows a project created with `taf new my-tool --tool --docker`. Projects that reuse an existing image without `--docker` omit the Dockerfile and build workflow shown here.

```text
my-tool/
  taffish.toml
  src/
    main.taf
  docs/
    help.md
    interface.cwl
  docker/
    Dockerfile
  .github/
    workflows/
      build-image.yml
```

`taf new my-tool --tool --docker` creates a `docs/interface.cwl` template. Complete it in English as `help-v1` for the exact entry points and release. See the [developer guide](app-developer-guide.en.md) for readiness and publication checks. Original help, structured descriptions and image smoke checks serve different purposes. Correcting a [description revision](app-interfaces.en.md) alone does not require a new image tag.

## Image Naming And Tags

Recommended image format:

```text
ghcr.io/taffish/<app-name>:<version>-r<release>
```

Example:

```text
ghcr.io/taffish/blast:2.16.0-r1
```

Principles:

- The image tag should match the TAFFISH version id.
- Do not use `latest` as the official app reference.
- Do not overwrite published tags.
- If the Dockerfile is fixed but the upstream version is unchanged, increase the release, for example `2.16.0-r2`.

## `taffish.toml`

For a project that builds its own image, use the container metadata below. To reuse an image, omit `dockerfile` and `build_platforms` but still provide `[smoke]` as described below:

```toml
[container]
image = "ghcr.io/taffish/my-tool:0.1.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"
```

Rules:

- `image` should match the app version id: `<version>-r<release>`.
- For an existing image, `taf new my-tool --tool --image ghcr.io/taffish/my-tool:0.1.0-r1` creates a project with an image reference and smoke metadata. Add `--docker` for a Dockerfile and build workflow. If you set `dockerfile`, give a project-relative path to an existing file.
- With `--docker`, `build_platforms` defaults to `linux/amd64,linux/arm64`. Check upstream support and actual builds for each platform before release. If the tool supports only amd64, set the list to `linux/amd64`. The workflow requires an image for every declared platform.
- Containerized apps must also provide `[smoke]` metadata before they can pass `taf check` and public Hub indexing.

## `src/main.taf`

Both examples forward option text using `::*ARGV*::`. With a command name as the first runtime argument, `<taf-app:...>` runs that command and its arguments instead. For spaces or shell characters, [compare the launcher preview with the arguments received](taf-script-tutorial.en.md#wrapper-calls) first.

Generic container backend:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

Explicit backend:

```taf
<taf-app:docker:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

Prefer the generic `container` tag for published apps when the image is portable across supported backends. Use explicit `docker` or `podman` tags when a tool or local development setup depends on one backend.

## Smoke Metadata

TAFFISH `0.8.0` adds `[smoke]` metadata for containerized apps. It describes
cheap checks that prove the final image contains the expected executable and can
run a minimal command.

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

For commands that need nested quoting, keep the outer TOML string in double
quotes and prefer single quotes inside the shell snippet:

```toml
test = ["python -c 'import vina, rdkit, meeko, gemmi, prody'"]
```

TOML escapes such as `\"` are valid, but the single-quote style is usually less
fragile because smoke `test` commands are executed through `sh -c` inside the
container.

Guidelines:

- Keep smoke checks short and deterministic.
- Use `exist` for command availability checks.
- Use `test` for minimal commands such as `tool --help`, `tool -h`, or
  `tool --version`.
- Do not require network access, large reference data, or user credentials.
- Replace every default `TODO` placeholder before `taf check` or `taf publish`.

`taf check` validates the metadata without running the container. After the image
is pushed, the Hub Index checks its digest and platforms and runs the smoke checks.
The backend selected by `[smoke].backend` (Docker by default) is **required**:
if its smoke check fails, the new version is not indexed. Other configured
backends are **advisory**: failures are reported by backend but do not by
themselves block indexing.

## Runtime Mounts And Working Directory

Containerized TAFFISH apps are not isolated from the user's working directory.
At runtime, TAFFISH normally:

- sets the container working directory to the current TAFFISH workdir;
- bind-mounts the user's home directory into the same path inside the container;
- bind-mounts the current workdir into the same path inside the container;
- passes common environment variables such as `HOME` and `USER`.

Starting with 0.13.2, the generated shell quotes automatic home and working directory mounts and the container working directory, preserving spaces and brackets. It does not quote tool arguments for you. In handwritten shell, `::*WORKDIR*::` and `::*LOADDIR*::` insert native paths. Check unquoted uses: `sample[1]` can match `sample1`. Use `"$PWD"` for the shell’s current directory.

For upstream `--help`, a simplified Podman command looks like this (illustrative image):

```sh
podman run --rm -i \
  -w "$PWD" \
  -v "$HOME:$HOME" \
  -v "$PWD:$PWD" \
  -e "HOME=$HOME" \
  -e "USER=$USER" \
  ghcr.io/taffish/my-tool:0.1.0-r1 \
  my-tool --help
```

This makes local input and output paths work naturally, but it also means that a
host directory can hide an image directory with the same path. Avoid running
containerized taf apps from host system paths that are important inside images,
especially:

```text
/bin
/usr/bin
/usr/local/bin
/lib
/usr/lib
/opt
```

For example, if a container image installs `augustus` under `/usr/bin`, and the
user runs `taf-augustus` while the host current directory is also `/usr/bin`, the
bind mount may hide the container's original `/usr/bin`. The result can look
like:

```text
augustus: executable file not found in $PATH
```

Run TAFFISH apps from a project directory, data directory, or scratch directory
instead, such as:

```sh
mkdir -p ~/work/taffish-runs/augustus-test
cd ~/work/taffish-runs/augustus-test
taf-augustus -- --help
```

<a id="image-pulls"></a>

### Automatic Image Pulls

Scripts generated by 0.13.2 send automatic `pull` output to stderr, keeping progress out of the tool’s stdout. If the pull fails, the script stops before `run` or `exec`. Docker and Podman return the `pull` exit code; the Apptainer branch returns 1.

The calling shell still determines pipeline status, and `2>&1` can merge the streams again. To diagnose failures, run the command on its own and save `taf_status=$?` immediately, before reading the log. If the shell exits on error, save the status in the failure branch of an `if` statement.

## Dockerfile Advice

These lines prepare a build environment. They do not install `my-tool`:

```dockerfile
FROM debian:12

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      build-essential \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /build

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=my-tool
```

- Specify the base image version and working directory. Pin the upstream release URL instead of downloading from a moving branch.
- Use `--no-install-recommends` and avoid `apt-get upgrade` unless specifically needed.
- Remove package manager caches, source archives and temporary files. Keep test data and large documentation bundles out of the image.
- Use image labels to identify the maintainer and source.

## Multi-Stage Builds

For compiled tools, keep the compiler, source and intermediate files in the build stage. The `example.org` URL is a placeholder. Substitute a real release, verify the download and adjust the paths, build commands and runtime libraries to match.

```dockerfile
FROM debian:12 AS build

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      build-essential \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /build

RUN curl -fL -o tool.tar.gz https://example.org/tool-1.0.0.tar.gz \
 && tar -xzf tool.tar.gz \
 && cd tool-1.0.0 \
 && make

FROM debian:12

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates \
      libgomp1 \
 && rm -rf /var/lib/apt/lists/*

COPY --from=build /build/tool-1.0.0/bin/tool /usr/local/bin/tool

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=tool
```

Only install runtime dependencies in the final image and copy in the resulting executable. This example assumes `tool` requires `libgomp1`.

## APT Hygiene

Update, install and clean up in the same layer. For example, if both libraries are needed at runtime:

```dockerfile
RUN apt-get update \
 && apt-get install -y --no-install-recommends libgomp1 zlib1g \
 && rm -rf /var/lib/apt/lists/*
```

Avoid splitting the update and install into separate layers. This can reuse a stale index and leave cached data in an earlier layer even after cleanup:

```dockerfile
RUN apt-get update
RUN apt-get install -y libgomp1 zlib1g
```

## Environment Variables

Prefer installing executables in:

```text
/usr/local/bin
```

For a custom directory, extend `PATH`:

```dockerfile
ENV PATH=/opt/my-tool/bin:$PATH
```

TAFFISH images often set the following variables to identify their origin. The upstream tool does not require them:

```dockerfile
ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=my-tool
```

Avoid overriding global thread counts, temporary directories or language-specific runtime paths unless the tool needs them.

## GitHub Actions

In TAFFISH 0.13.2, `taf new my-tool --tool --docker` generates the app repository’s image workflow. It validates the source and manifest, builds each declared `linux/amd64` or `linux/arm64` image on a matching native runner with a separate cache, then publishes the versioned manifest from verified platform results. A manual dispatch can rebuild one platform. Publishing the manifest still requires images for all declared platforms from the same commit. Older app tags keep the workflow they shipped with; do not infer their runner from the current scaffold.

The app Action owns the image build and push. The Index independently inspects the published image and applies its required and advisory smoke policies; creating a tag alone does not prove either stage passed.

## GHCR Visibility

After publishing an image, confirm that the GHCR package is public. Otherwise users may install the app but fail to pull the image at runtime.

TAFFISH mirror config, supported since `0.2.0`, can rewrite index and app
repository access, but it does not automatically rewrite container image
registries. If users cannot access GHCR, the app must publish or declare an
image source that those users can reach.

Checklist:

- The package belongs to the intended account or organization (`taffish` in the official example).
- Package visibility is public.
- The image tag exists.
- The image tag matches `taffish.toml`.

## Local Testing

These examples use the `my-tool ::*ARGV*::` entry above and a tool that supports `--help`. Replace the example image address, match its tag to the full project version and replace the `[smoke]` `TODO` placeholders. Choose one of the following examples and run it from the project root.

**Reuse an existing image.** `taf new ... --image` without `--docker` does not declare a Dockerfile. Plain `taf build` creates only the launcher and snapshot. Make sure Docker can access the specified image:

```sh
taf check
taf build
taf run --backend docker -- --help
```

**Build the image and launcher.** Both `taf build --all` and `taf build --image` require `[container]` to declare `image` and `dockerfile`, and the file must exist. Declaring only `image` makes both commands fail. To build both artifacts with Docker:

```sh
taf check
taf build --all --backend docker
taf run --backend docker -- --help
```

**Build only the image.** This Podman example leaves the launcher unchanged. Use the same backend to build and test the local image:

```sh
taf check
taf build --image --backend podman
taf run --backend podman -- --help
```

Each `taf run` above runs the working project and forwards `--help` to the upstream tool. To read the wrapper help, use `target/taf-my-tool-v0.1.0-r1 --help`. If you built only the image, first run `taf build` to create or refresh the launcher.

If repeated Podman runs fail with `crun: create keyring ... Disk quota
exceeded`, see
[Podman Machine Or crun Errors](troubleshooting.en.md#podman-machine-or-crun-errors).

<a id="backend-selection"></a>

### Choose A Backend

Each step selects a backend from its own tag at compile time. Finding the executable does not guarantee that the service or image is available.

- Candidates include `container` (e.g. `<container:...>` or `<docker/container:...>`): `taf run -b NAME` or `--backend NAME` takes precedence over `TAFFISH_CONTAINER_BACKEND`. Compilation fails if the requested backend is unavailable. With neither set, pick the first available candidate in tag order, expanding `container` in place to Apptainer, Podman, Docker by default.
- Concrete backends only (e.g. `<docker/podman:...>`): ignore both overrides and pick the first available candidate in the declared order. No available candidate means compilation fails.

Starting with 0.13.2, `taf run --backend podman` passes the explicit request through every automatically compiled inline Flow call, even under a parent with no container. The step below still uses Docker, while other nested `<container:...>` steps use Podman. To make an exception for a child, name only concrete backends in its tag:

```taf
<taf-app:docker:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --help
```

If an app truly requires one backend, use an explicit backend tag in `src/main.taf`.
If the app is portable but needs different runtime flags on different backends,
keep the generic `container` tag and use TAFFISH `0.9.0` structured runtime
arguments instead:

```taf
<taf-app:container:ghcr.io/taffish/my-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-tool ::*ARGV*::
```

Use `$@[target: args]` for app-specific requirements. For example, if a tool app
needs GPU access as part of its normal function, the app should declare those
backend-specific GPU arguments in `src/main.taf`. Do not make every user supply
them manually.

For installed `taf-*` commands or direct `taffish` compilation, use
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` to force generic
container tags without editing the app:

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile --help
```

Without an explicit `taf run --backend` request, each compilation reads the environment at that point. A standalone `taf compile` or MCP preview does not pin the backend for subsequent child compilations.

For one-off local policy that is not part of the app implementation, use backend
runtime-argument environment variables:

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_APPTAINER_RUN_ARGS="--bind /scratch:/scratch" taf-my-tool ...
```

These variables are for machine, cluster, site, platform, or single-run
differences. They append to the generated runtime command after app-declared tag
arguments.

You can also test the container directly:

```sh
docker run --rm ghcr.io/taffish/my-tool:0.1.0-r1 my-tool --help
```

## Common Issues

Image too large:

- Use multi-stage builds.
- Remove source archives and build caches.
- Use `--no-install-recommends`.
- Install runtime dependencies only.

Users cannot pull image:

- Check GHCR visibility.
- Check organization and package permissions.
- Check whether the tag exists.

`taf check` reports image tag mismatch:

- Confirm `[package].version` and `[package].release`.
- Confirm `[container].image`.
- Confirm the image in `src/main.taf`.

`taf build --image` succeeds but `taf run` cannot find the image:

- Confirm `taf build --image --backend ...` and `taf run --backend ...` use the same backend.
- If `src/main.taf` uses `<taf-app:container:...>`, runtime selection may choose a different available backend.
- Prefer `taf run --backend ...` for temporary selection. Use explicit tags only if the app actually requires a specific backend.
- For installed commands, set `TAFFISH_CONTAINER_BACKEND=...` when you need the same backend outside `taf run`.

Multi-platform build fails:

- First confirm that `linux/amd64` builds successfully.
- Check whether the upstream tool supports `linux/arm64`.
- If only `linux/amd64` is supported, adjust `build_platforms` and document support before release.
