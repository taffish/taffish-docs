# Reproducible Bioinformatics with TAFFISH

[English](agent-skill.en.md) | [中文](../zh/agent-skill.cn.md)

**For TAFFISH 0.13.2.** After installation, check the path of the Skill your client actually loads. Multiple copies can coexist and discovery order varies by client. Previous guides: [0.13.1](https://github.com/taffish/taffish-docs/blob/v0.13.1/en/agent-skill.en.md) / [0.13.0](https://github.com/taffish/taffish-docs/blob/v0.13.0/en/agent-skill.en.md).

## Which entry point do I need?

| Question | Start here | What it establishes |
| --- | --- | --- |
| What does this App version offer? | [Hub](taffish-hub.en.md) | Public releases, examples and available descriptions. No local installation required. |
| Can I repeat this analysis? | Skill | Guides the assistant in checking inputs, versions, commands and missing evidence. |
| What is actually installed? | [Local MCP](taffish-mcp.en.md) or `taf which` | Local records in one scope. A command preview is not an execution result. |

The Skill gives a compatible assistant instructions for reading or drafting TAF scripts, checking options and comparing results. It can work from records you supply or from public documentation alone. Loading the instructions leaves Apps and client settings unchanged.

## Try a small comparison

> I have a record that says “FastQC 0.12.1”. What else would I need to repeat the analysis? Check the public release and my local installation if available. Report the two sources separately. Stop before installing or running anything.

The upstream version alone leaves the packaging revision open. [Check the public releases](https://taffish.github.io/ai/fastqc/index.json). If `0.12.1-r1` is a candidate, compare `taf which fastqc 0.12.1-r1 --json`. Leave the installation unconfirmed if you lack local evidence.

For a rerun, record the exact command, input checksums, image, backend, outputs and comparison criteria. The Skill includes a worksheet in `assets/handoff.md`. A matching version alone cannot establish that results match.

<a id="check-draft"></a>

## Ask an assistant to check a draft

First [verify that the connection](#verify-the-connection) uses `readonly` mode. A server launched separately by the Skill inherits its own environment. A prompt cannot change its permissions.

> Use Reproducible Bioinformatics to check the TAF below. The input filename is `demo reads.txt`. Explain the error, make the smallest correction and preview it through read-only MCP. Return the corrected TAF. Do not write files or run the script.

The placeholder in this draft is missing its closing `::`.

```text
<shell>
cat "::$1"
```

1. Ask the assistant to check the draft with `taffish_validate_source`. Read `error.message` and `error.hint`. Expect line 2, column 6 in this example. Correct the line to `cat "::$1::"`.
2. Preview the revised draft with `taffish_compile_source`. If the compiler reports a missing `$1`, keep the required placeholder and pass `"args":["demo reads.txt"]`. Use one array element per path.
3. Look for `cat "demo reads.txt"` in the generated shell. Both words should form a single filename. Repeat with another sample path containing a space. If the check still fails, report the step and retain the original error.

This example covers ordinary spaces. Review quoting separately for other shell metacharacters. Without MCP, an assistant with permission to use the local terminal can compile a preview using the [TAF tutorial](taf-script-tutorial.en.md). If only the text is available, label the draft as uncompiled.

For a Flow, ask “Where does the second step of this pipeline actually read from? Did the parent pass each argument containing spaces intact?” Compare the [generated shell and step arguments](taffish-mcp.en.md#shell-pages). Running a plan through MCP still requires [independent approval](taffish-mcp.en.md#safety-model).

## Turn a terminal command into a preview

> Check this release’s entry point and translate my command into a read-only preview. Keep the program, subcommand and the tool’s own `--`. The title `A (B)` should be one argument. Identify any further shell parsing. Do not run the command.

The bundled `references/apps.md` and `references/workflows.md` cover [moving a wrapper call](taf-script-tutorial.en.md#wrapper-calls). Put `--compile` first for a standard launcher preview. **`-- --compile` selects execution.** In MCP, [typed planning](taffish-mcp.en.md#app-values) takes original `values`. [Wrapper compilation](taffish-mcp.en.md#wrapper-preview) takes the remaining strings after launcher processing as `args`. Ask which layer the assistant checked. Successful compilation cannot prove that the tool received the title intact.

## Find the Skill

Starting with 0.13.0, [platform packages](quick-start.en.md#install) include `reproducible-bioinformatics`. The installer manages one copy under `<TAFFISH_HOME>/share/skills/`. Standard personal installations link it from the two locations below. A [shared installation](system-administration.en.md) leaves personal directories alone. Use the installer's `--dry-run` to preview the paths.

```sh
readlink ~/.agents/skills/reproducible-bioinformatics
readlink ~/.claude/skills/reproducible-bioinformatics
```

If you import the Skill independently, keep the entire `reproducible-bioinformatics` directory, including `SKILL.md`, scripts and references. The TAFFISH installer leaves independent copies unchanged.

Refresh the client's Skill list or restart it, then check the **loaded path**. An older `taffish` entry or another copy may also appear. Links alone cannot confirm that the client found or used the Skill.

**Installed successfully but missing links?** An explicit nonempty path makes the installation custom, even if it matches the default. Custom installs create no new links by default. Check both the command line and the environment:

- `--prefix`, `--bin-dir` and `--taffish-home` override their respective installer-only variables: `TAFFISH_INSTALL_PREFIX`, `TAFFISH_INSTALL_BIN_DIR` and `TAFFISH_INSTALL_HOME`.
- An explicit command directory or data directory takes priority. The prefix fills in only missing paths, using `<prefix>/bin` and `<prefix>/share/taffish` respectively.
- Any remaining paths use the defaults for the installation scope. Setting `TAFFISH_USER_HOME` for a personal install or either `TAFFISH_SYSTEM_HOME` or `TAFFISH_SYSTEM_BIN_DIR` for a system install also makes the installation custom.

To create all links, pass `--skill-links all` without `--no-skill`.

| Installer option | Effect |
| --- | --- |
| `--skill-links all` / `detected` | The default is `all` when you leave paths unset. With `detected`, the general link is created and client links are added only if the parent, such as `~/.claude`, already exists. |
| `--skill-links none` | Update the managed copy without creating links. Existing links see the update. Repeat your choice on each upgrade. |
| `--no-skill` | Skip deployment and remember the choice for this home. Existing copies and links remain usable. |
| `--with-skill` | Re-enable deployment and restore missing links, defaulting to `all`. Any explicit `--skill-links` choice, including `none`, also re-enables deployment. |

Use the [0.13.2 installer](quick-start.en.md#migration) to update all three commands and the managed Skill together. The original 0.13.0 script recognizes only the Skill in the 0.13.0 package. Neither `taf update` nor `taf upgrade` updates it. Pre-0.13 or nonstandard packages, individual executable downloads, `--verify none` and personal installations as root skip deployment. Explicit requests to deploy in those cases fail. Check the [installation summary and receipt](troubleshooting.en.md#receipt) even if the commands work.

## Verify the connection

An assistant with shell access can start a separate `taffish-mcp` process through `scripts/mcp.sh` without [registering a server](mcp-clients.en.md). The script takes no arguments. It uses a trusted absolute `TAFFISH_MCP_BIN` if set, otherwise the installed binding in `<TAFFISH_HOME>/share/skills/.taffish-local`. A standalone copy searches absolute directories in `PATH`. An invalid override or binding stops startup.

The process runs as the caller and inherits `TAFFISH_MCP_MODE`. The default `classic` permits management writes and disables execution. For read-only access set `TAFFISH_MCP_MODE=readonly` in the environment that launches the script. A registered server has its own settings.

Before use and after an upgrade or rollback, reconnect and check each service with `taffish_get_version` and `tools/list`. For read-only use, require `mode=readonly`, `management_enabled=false`, `execution_enabled=false` and a matching tool list. If the server omits the mode, stop using that connection for read-only work. [MCP permissions](security-model.en.md) leave separate shell access unchanged. Keep credentials and sensitive records out of prompts.
