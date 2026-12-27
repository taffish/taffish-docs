# 容器化 app 最佳实践

[English](../en/container-apps.en.md) | [中文](container-apps.cn.md)

生信工具经常依赖复杂系统包、编译环境、运行库和外部数据。TAFFISH 推荐把这类 tool app 容器化，再通过 `.taf` 提供稳定命令入口。

本文是容器实践专题。字段语义以 [`taffish.toml` 规范](taffish-toml-spec.cn.md)
为准；从创建到发布的完整流程见 [TAFFISH app 开发者指南](app-developer-guide.cn.md)；
官方 Hub app 的最终精修 checklist 见 [官方 taf-app 精修手册](taf-app-curation-guide.cn.md)。

## 目录

- [什么时候使用容器](#什么时候使用容器)
- [基本结构](#基本结构)
- [镜像命名与 tag](#镜像命名与-tag)
- [`taffish.toml`](#taffishtoml)
- [`src/main.taf`](#srcmaintaf)
- [Smoke 元数据](#smoke-元数据)
- [运行时挂载与工作目录](#运行时挂载与工作目录) · [镜像拉取](#image-pulls)
- [Dockerfile 建议](#dockerfile-建议)
- [多阶段构建](#多阶段构建)
- [APT 安装建议](#apt-安装建议)
- [运行路径与环境变量](#运行路径与环境变量)
- [GitHub Actions](#github-actions)
- [GHCR 可见性](#ghcr-可见性)
- [本地测试](#本地测试) · [选择后端](#backend-selection)
- [常见问题](#常见问题)

## 什么时候使用容器

推荐使用容器的情况：

- 上游工具需要编译。
- 上游工具依赖很多系统库。
- apt/conda 安装结果随时间变化。
- 用户本地很难安装依赖。
- 希望 tool app 在 Linux/macOS 上表现一致。
- 需要同时支持 Docker、Podman 或 Apptainer。

可以不使用容器的情况：

- app 只是简单 shell 包装。
- 上游工具是纯脚本并且依赖很少。
- app 本身是 flow，只调用其他 taf app。

## 基本结构

以下是使用 `taf new my-tool --tool --docker` 的项目结构节选。复用已有镜像且未使用 `--docker` 的项目没有下面的 Dockerfile 和构建工作流。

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

`taf new my-tool --tool --docker` 会生成 `docs/interface.cwl` 模板。将它写成与实际入口及包装版本一致的英文 `help-v1`，再按[开发指南](app-developer-guide.cn.md)核对 `ready` 和发布条件。原版帮助、结构化说明与镜像自检是三种不同材料。仅更正已发布版本的参数说明时可另发[描述修订](app-interfaces.cn.md)，无需改镜像标签。

## 镜像命名与 tag

推荐格式：

```text
ghcr.io/taffish/<app-name>:<version>-r<release>
```

例如：

```text
ghcr.io/taffish/blast:2.16.0-r1
```

原则：

- 镜像 tag 应与 TAFFISH version id 一致。
- 不要用 `latest` 作为 app 的正式引用。
- 不要覆盖已发布 tag。
- 如果 Dockerfile 修复但上游版本不变，增加 release，例如 `2.16.0-r2`。

## `taffish.toml`

自行构建镜像时的容器元数据。若只复用已有镜像，省去 `dockerfile` 和 `build_platforms`，仍需填写下文的 `[smoke]`：

```toml
[container]
image = "ghcr.io/taffish/my-tool:0.1.0-r1"
dockerfile = "docker/Dockerfile"
build_platforms = "linux/amd64,linux/arm64"
```

规则：

- `image` 应与 app version id 一致：`<version>-r<release>`。
- 使用已有镜像时，`taf new my-tool --tool --image ghcr.io/taffish/my-tool:0.1.0-r1` 只生成镜像引用和 smoke 配置等项目文件。需要 Dockerfile 和构建工作流时，加上 `--docker`。若声明 `dockerfile`，填写项目内已有文件的相对路径。
- `--docker` 默认在 `build_platforms` 中列出 `linux/amd64,linux/arm64`。发布前逐一核实上游支持和实际构建结果。只支持 amd64 时改为 `linux/amd64`，工作流要求声明的每个平台都能提供镜像。
- 容器化 app 还必须提供 `[smoke]` 元数据，才能通过 `taf check` 和官方 Hub 索引。

## `src/main.taf`

以下两个例子都用 `::*ARGV*::` 转发选项文本。若首个实际参数是命令名，`<taf-app:...>` 改为执行指定命令，后接其参数。涉及空格或 shell 字符时，先[对照启动器的预览与实际传参](taf-script-tutorial.cn.md#wrapper-calls)。

通用容器 backend：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

显式 backend：

```taf
<taf-app:docker:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool ::*ARGV*::
```

如果镜像可以在支持的 backend 之间移植，发布 app 时优先使用通用 `container` 标签。只有工具或本地开发环境明确依赖某个 backend 时，才使用显式 `docker` 或 `podman` 标签。

## Smoke 元数据

TAFFISH `0.8.0` 为容器化 app 增加了 `[smoke]` 元数据。它用于描述低成本检查，
证明最终镜像中存在目标可执行文件，并且可以运行一个最小命令。

```toml
[smoke]
backend = "docker"
timeout = 60
exist = ["my-tool"]
test = ["my-tool --help"]
```

如果命令本身需要嵌套引号，建议外层继续使用 TOML 双引号，shell 片段内部使用单引号：

```toml
test = ["python -c 'import vina, rdkit, meeko, gemmi, prody'"]
```

`\"` 这类 TOML 转义是合法的，但 smoke `test` 命令最终会在容器中通过 `sh -c`
执行；使用单引号通常更清楚，也更不容易写错。

建议：

- smoke 检查应短小、确定、可重复。
- 用 `exist` 检查命令是否在容器 `PATH` 中。
- 用 `test` 运行最小命令，例如 `tool --help`、`tool -h` 或 `tool --version`。
- 不要依赖网络、大型参考数据或用户凭证。
- 在 `taf check` 或 `taf publish` 前替换所有默认 `TODO` 占位。

`taf check` 只校验元数据，不运行容器。镜像推送后，Hub Index 会检查镜像摘要和平台，
并运行 smoke 检查。`[smoke].backend` 指定的后端（默认 Docker）是**必需后端（required）**：
其 smoke 检查失败，新版本就不会被收录。其余已配置的后端是**建议性后端（advisory）**：
失败会按后端记录在报告中，但本身不阻止收录。

## 运行时挂载与工作目录

容器化 TAFFISH app 并不是完全脱离用户工作目录运行。运行时，TAFFISH 通常会：

- 把容器内工作目录设置为当前 TAFFISH workdir；
- 把用户 home 目录按相同路径 bind mount 进容器；
- 把当前 workdir 按相同路径 bind mount 进容器；
- 传入 `HOME`、`USER` 等常见环境变量。

从 0.13.2 起，生成的 Shell 为自动挂载的主目录、工作目录及容器内工作目录加上引号，保留路径中的空格和方括号。这不会替工具参数加引号。手写 Shell 时，`::*WORKDIR*::` 和 `::*LOADDIR*::` 插入原生路径；检查未加引号的用法，避免 `sample[1]` 匹配到 `sample1`。要引用 Shell 当前目录，可用 `"$PWD"`。

以上游 `--help` 为例，简化后的 Podman 命令如下（示意镜像）：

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

这让本地输入输出路径可以自然工作，但也意味着宿主机目录可能遮住容器镜像里的同名
目录。不要在容器内部重要路径对应的宿主机系统目录下运行容器化 taf app，尤其是：

```text
/bin
/usr/bin
/usr/local/bin
/lib
/usr/lib
/opt
```

例如某个镜像把 `augustus` 安装在 `/usr/bin`，如果用户在宿主机 `/usr/bin` 下运行
`taf-augustus`，bind mount 可能遮住容器原本的 `/usr/bin`，最后看起来就像：

```text
augustus: executable file not found in $PATH
```

建议在项目目录、数据目录或临时工作目录中运行 TAFFISH app，例如：

```sh
mkdir -p ~/work/taffish-runs/augustus-test
cd ~/work/taffish-runs/augustus-test
taf-augustus -- --help
```

<a id="image-pulls"></a>

### 镜像拉取

0.13.2 生成的脚本把自动 `pull` 的输出送到标准错误（stderr），不会混入工具的标准输出（stdout）。拉取失败时脚本在 `run` 或 `exec` 前停止，Docker 和 Podman 分支返回 `pull` 的退出码，Apptainer 分支返回 1。

外层 Shell 仍决定管道的退出状态；`2>&1` 会重新合并两路输出。排错时单独运行命令，立即用 `taf_status=$?` 保存退出码，再查看日志。若 Shell 遇错即退出，在 `if` 的失败分支中保存。

## Dockerfile 建议

以下片段演示如何准备构建环境，尚未安装 `my-tool`：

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

- 指定基础镜像版本和工作目录，固定上游 release 的下载地址，避免引用随时会变化的分支。
- 用 `--no-install-recommends` 精简依赖，没有明确需要时避免 `apt-get upgrade`。
- 清理包管理器缓存、源码包和临时文件，避免把测试数据和大型文档打进镜像。
- 建议用镜像标签（labels）标明维护者和源码出处。

## 多阶段构建

编译型工具可以把编译器、源码和中间文件留在构建阶段。下面的 `example.org` 地址是占位符；请替换为真实发布包，核对下载内容，并按实际目录、构建命令和运行库调整示例。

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

最终镜像只需安装运行时依赖，复制产出的程序。示例假设 `tool` 需要 `libgomp1`。

## APT 安装建议

在同一层更新索引、安装依赖并清理缓存。例如，若运行时需要这两个库：

```dockerfile
RUN apt-get update \
 && apt-get install -y --no-install-recommends libgomp1 zlib1g \
 && rm -rf /var/lib/apt/lists/*
```

避免把更新和安装拆成两层，否则可能复用旧索引，且清理后仍有缓存留在早期层中：

```dockerfile
RUN apt-get update
RUN apt-get install -y libgomp1 zlib1g
```

## 运行路径与环境变量

建议把可执行文件安装到：

```text
/usr/local/bin
```

若安装在自定义目录，补充 `PATH`：

```dockerfile
ENV PATH=/opt/my-tool/bin:$PATH
```

TAFFISH 镜像通常用以下变量标明来源，上游软件本身不要求它们：

```dockerfile
ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=my-tool
```

除非工具需要，避免在镜像里覆盖全局线程数、临时目录或语言运行时路径。

## GitHub Actions

带 Dockerfile 的 app 应在自己的仓库中构建镜像。

在 TAFFISH 0.13.2 中，`taf new my-tool --tool --docker` 生成 app 仓库自己的镜像 workflow。它先核对源码和 manifest，再为声明的 `linux/amd64` 或 `linux/arm64` 分别使用匹配的原生 runner 和独立缓存构建，最后根据核验过的平台结果发布版本化 manifest。手动触发可以补建单个平台。合成发布清单仍须取得同一提交下所有声明平台的镜像。旧 tag 保留当时的 workflow，不能用当前模板推断旧版本使用的 runner。

镜像构建与推送由 app Action 负责。Index 独立检查已发布镜像并执行 required/advisory smoke 策略；创建 tag 本身不能证明这两个阶段已经通过。

## GHCR 可见性

镜像发布后，需要确认 GHCR package 是 public。否则用户安装后运行 app 时可能无法拉取镜像。

TAFFISH 镜像配置从 `0.2.0` 开始支持，可以重写 index 和 app 仓库访问路径，但不会自动重写
容器镜像 registry。如果用户无法访问 GHCR，app 需要发布或声明这些用户可访问的镜像来源。

检查项：

- package 属于预期的账号或组织（官方示例为 `taffish`）。
- package visibility 是 public。
- image tag 存在。
- image tag 与 `taffish.toml` 一致。

## 本地测试

示例使用上面的 `my-tool ::*ARGV*::` 入口和支持 `--help` 的工具。先将示意地址换为可用镜像，核对镜像标签与项目完整版本，替换 `[smoke]` 的 `TODO`。再选以下一种方式，在项目根目录运行。

**复用已有镜像。** `taf new ... --image` 不加 `--docker` 时不会声明 Dockerfile。普通 `taf build` 只生成启动器和快照。请确认 Docker 可以使用指定镜像：

```sh
taf check
taf build
taf run --backend docker -- --help
```

**自行构建镜像和启动器。** `taf build --all` 和 `taf build --image` 都要求 `[container]` 声明 `image` 和 `dockerfile`，且文件存在。只声明 `image` 时两种命令都会报错。使用 Docker 构建两者：

```sh
taf check
taf build --all --backend docker
taf run --backend docker -- --help
```

**只构建镜像。** 例如使用 Podman，不更新启动器。始终用同一后端构建并试运行本地镜像：

```sh
taf check
taf build --image --backend podman
taf run --backend podman -- --help
```

以上 `taf run` 运行当前项目，将 `--help` 交给上游工具。若要查看包装帮助，请执行 `target/taf-my-tool-v0.1.0-r1 --help`。如果刚才只构建了镜像，请先运行 `taf build` 生成或更新启动器。

如果频繁运行 Podman 时出现 `crun: create keyring ... Disk quota exceeded`，见
[Podman machine 或 crun 报错](troubleshooting.cn.md#podman-machine-或-crun-报错)。

<a id="backend-selection"></a>

### 选择后端

每一步编译时按自己的标签选择后端。检测到后端程序不代表镜像或服务可用。

- 候选含 `container`（如 `<container:...>`、`<docker/container:...>`）：`taf run -b NAME` 或 `--backend NAME` 优先于 `TAFFISH_CONTAINER_BACKEND`。指定的后端不可用就编译失败。都未指定时按标签顺序选择首个可用项，遇到 `container` 时默认依次尝试 Apptainer、Podman、Docker。
- 只列具体后端（如 `<docker/podman:...>`）：不受上述指定影响，按声明顺序选首个可用项。没有可用候选就编译失败。

从 0.13.2 起，`taf run --backend podman` 把显式请求逐层传给 Flow 自动编译的内联调用，即使父层没有容器。下例仍用 Docker，其他嵌套的 `<container:...>` 步骤用 Podman。子步骤如需例外，在标签中只写具体后端：

```taf
<taf-app:docker:ghcr.io/taffish/my-tool:0.1.0-r1>
my-tool --help
```

如果 app 确实只能使用某一个后端，可以在 `src/main.taf` 中使用显式后端标签。如果
app 本身可以移植，但不同后端需要不同 runtime 参数，应保留泛化 `container` 标签，并使用
TAFFISH `0.9.0` 的结构化 runtime 参数：

```taf
<taf-app:container:ghcr.io/taffish/my-tool:1.0.0-r1$@[docker: --gpus all][podman: --device nvidia.com/gpu=all][apptainer: --nv]>
my-tool ::*ARGV*::
```

`$@[target: args]` 用于 app 自身运行需求。例如某个 tool app 的正常功能就需要
GPU，那么对应后端的 GPU 参数应该写在 `src/main.taf` 中，不应该要求每个用户每次手动提供。

对于已经安装好的 `taf-*` 命令，或者直接使用 `taffish` 编译时，可以用
`TAFFISH_CONTAINER_BACKEND=apptainer|podman|docker` 强制泛化容器标签，而不需要
修改 app：

```sh
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 -- --help
TAFFISH_CONTAINER_BACKEND=podman taf-my-tool-v0.1.0-r1 --compile --help
```

没有显式的 `taf run --backend` 请求时，每次编译读取当时的环境。单独的 `taf compile` 或 MCP 预览不会替后续子编译锁定后端。

如果是和 app 实现无关的单次本地策略，则使用 backend runtime 参数环境变量：

```sh
TAFFISH_DOCKER_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_PODMAN_RUN_ARGS="--platform linux/amd64" taf-my-tool ...
TAFFISH_APPTAINER_RUN_ARGS="--bind /scratch:/scratch" taf-my-tool ...
```

这些变量用于机器、集群、站点、平台或单次运行差异。它们会追加到生成的 runtime
命令末尾，位于 app 在 tag 中声明的参数之后。

也可以直接测试容器：

```sh
docker run --rm ghcr.io/taffish/my-tool:0.1.0-r1 my-tool --help
```

## 常见问题

镜像太大：

- 使用多阶段构建。
- 删除源码包和编译缓存。
- 使用 `--no-install-recommends`。
- 只安装运行时依赖。

用户无法拉取镜像：

- 检查 GHCR visibility。
- 检查组织和 package 权限。
- 检查 tag 是否存在。

`taf check` 报镜像 tag 不匹配：

- 确认 `[package].version` 和 `[package].release`。
- 确认 `[container].image` tag。
- 确认 `src/main.taf` 中 `<taf-app:container:...>` 的镜像。

`taf build --image` 成功，但 `taf run` 找不到镜像：

- 确认 `taf build --image --backend ...` 和 `taf run --backend ...` 使用同一个后端。
- 如果 `src/main.taf` 写的是 `<taf-app:container:...>`，运行时可能自动选择了别的可用后端。
- 优先用 `taf run --backend ...` 临时指定后端。只在 app 确实依赖特定后端时才改用显式标签。
- 对于已经安装好的命令，如果需要在 `taf run` 之外固定同一后端，可以设置 `TAFFISH_CONTAINER_BACKEND=...`。

多平台构建失败：

- 先确认 amd64 单平台能通过。
- 检查上游工具是否支持 arm64。
- 如只支持 `linux/amd64`，发布前相应调整 `build_platforms`，并注明支持的平台。
