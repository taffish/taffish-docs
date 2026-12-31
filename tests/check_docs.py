"""Run with Python 3.11+: python3 -B tests/check_docs.py [--bin-dir /path/to/bin].

Offline. With the three TAFFISH 0.13.2 commands in --bin-dir, the optional mode
also tests the sample index, compiles TAF snippets, builds a temporary wrapper
and queries a read-only MCP subprocess. No real container engine is needed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.13.2"
FENCE = re.compile(r"^```(\w*) *\n(.*?)^``` *$", re.M | re.S)
LINK = re.compile(r"\[[^\]\n]+\]\(([^)\n ]+)\)")
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def anchors(prose):
    result = set(re.findall(r'<a (?:id|name)="([^"]+)"', prose))
    for title in re.findall(r"^#+ +(.+)$", prose, re.M):
        title = LINK.sub(lambda m: m[0].split("]")[0][1:], title)
        slug = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        result.add(slug)
    return result


def snippets(text, lang):
    return [b for kind, b in FENCE.findall(text) if kind == lang]


def code(text, kind):
    blocks = snippets(text, kind)
    if kind in ("sh", "dockerfile", "zsh"):
        # Localized explanatory comments may wrap differently.
        return [[line for line in b.splitlines() if line.strip()
                 and not line.lstrip().startswith("#")] for b in blocks]
    return blocks


def sample_index(text):
    """Combine the four separate fragments exactly as a reader would."""
    examples = [json.loads(b) for b in snippets(text, "json")]
    objects = [item for item in examples if isinstance(item, dict)]
    root, = (item for item in objects if item.get("schema_version") == "taffish.index/v1")
    packages, = (item for item in objects if any(
        isinstance(v, dict) and "versions" in v for v in item.values()))
    commands, = (item for item in objects if any(
        isinstance(v, dict) and "package" in v for v in item.values()))
    record, = (item for item in objects if "version_id" in item)
    return dict(root, packages=packages, commands=commands), record


def index_contract(text, path):
    index, record = sample_index(text)
    name, version = record["name"], record["version_id"]
    package = index["packages"][name]
    entry = package["versions"][version]
    check(package["name"] == name and package["latest"] == version
          and version == f"{record['version']}-r{record['release']}"
          and all(record[k] == v for k, v in entry.items()),
          f"{path}: package recommendation and version record disagree")
    command = record["command"]["name"]
    mapping = index["commands"][command]
    check(package["command"]["name"] == command and mapping["package"] == name
          and mapping["version"] in package["versions"],
          f"{path}: command selects an unknown package/version")
    check(record["trust"]["policy"] == "taffish.index/trust-v2"
          and record["source"]["ref"] == record["tag"] == "v" + version
          and re.fullmatch("[0-9a-f]{40}", record["source"]["commit"]),
          f"{path}: check the policy, source commit and release tag")


def flow_table(text):
    table, = (b for b in snippets(text, "text") if b.startswith("tool") and "version" in b)
    rows = [line.split("\t") for line in table.splitlines()]
    manifest, = (json.loads(b) for b in snippets(text, "json") if '"flow_version"' in b)
    check(rows[0] == ["tool", "version", "source"] and len(rows) >= 3
          and all(len(row) == 3 and all(row) for row in rows)
          and any(row[:2] == ["taf-" + manifest["flow"], manifest["flow_version"]]
                  for row in rows[1:]), "versions.tsv: expected tabs, Flow version and dependencies")
    return rows


def app_readme(text, name, preview):
    templates = [b for b in snippets(text, "text") if b.startswith("# taf-my-tool\n")]
    check(len(templates) == 1, f"{name}: expected one App README example")
    if len(templates) != 1:
        return
    template, = templates
    check(preview in template.splitlines(), f"{name}: use the source preview in the README template")
    doi = "https://doi.org/10.1093/bioinformatics/btag825"
    request = f"> If you use TAFFISH in your research, please [cite the TAFFISH paper]({doi})."
    reference = ("Han K et al. [TAFFISH: shell-native command-level reproducibility for "
                 f"bioinformatics]({doi}). *Bioinformatics*. 2026;42(12):btag825.")
    check(template.startswith(f"# taf-my-tool\n\nShort description.\n\n{request}\n\n"),
          f"{name}: place the TAFFISH citation request just after the introduction")
    _, _, last = template.rpartition("\n## License and Citation\n")
    upstream, _, citation = last.partition("\n\n### Citing TAFFISH\n\n")
    check("upstream citation" in upstream and citation.rstrip() == reference
          and template.count(doi) == 2,
          f"{name}: keep the upstream citation first and finish with the TAFFISH reference")


def audit():
    pages = {}
    n_links = n_blocks = 0
    for path in [*ROOT.glob("README*.md"), *ROOT.glob("*/*.md")]:
        text = path.read_text(encoding="utf8")
        prose = FENCE.sub("", text)
        check(not re.search(r"^```", prose, re.M), f"{path}: unpaired fence")
        check(not re.search(r"(?:docs-for-codex|/private/tmp/|/Users/[^.<>\s]+/)", text),
              f"{path}: private path")
        pages[path] = (text, prose, anchors(prose))
        for match in FENCE.finditer(text):
            kind, body = match.groups()
            number = text[:match.start()].count("\n") + 1
            where = f"{path.relative_to(ROOT)}:{number}"
            try:
                if kind == "json":
                    json.loads(body)
                elif kind == "toml":
                    tomllib.loads(body)
                elif kind == "sh":
                    parsed = subprocess.run(["/bin/sh", "-n"], input=body, text=True,
                                            capture_output=True)
                    check(parsed.returncode == 0, f"{where} {parsed.stderr.strip()}")
                else:
                    continue
                n_blocks += 1
            except ValueError as exc:
                errors.append(f"{where} {exc}")
    for path, (text, prose, _) in pages.items():
        for url in LINK.findall(prose):
            if url.startswith(("https://", "http://", "mailto:")):
                continue
            name, _, fragment = unquote(url).partition("#")
            dest = (path.parent / name).resolve() if name else path
            n_links += 1
            check(dest.is_relative_to(ROOT) and dest.exists() and (
                not fragment or fragment in pages.get(dest, (None, None, set()))[2]),
                f"{path.relative_to(ROOT)}: missing {url}")
        if path.parent == ROOT:
            check(f"TAFFISH {VERSION}" in prose and "/tree/v0.13.1" in prose,
                  f"{path.name}: current version or previous guide missing")
            if path.name == "README.md":
                peer = ROOT / "README.cn.md"
                check(peer in pages and "README.cn.md" in LINK.findall(prose)
                      and "README.md" in LINK.findall(pages[peer][1]),
                      "missing bilingual README navigation")
            continue
        en = path.parent.name == "en"
        peer = ROOT / ("zh" if en else "en") / path.name.replace(
            ".en.md" if en else ".cn.md", ".cn.md" if en else ".en.md")
        check(peer in pages, f"{path.name}: no translation")
        check(os.path.relpath(peer, path.parent) in LINK.findall(prose),
              f"{path.name}: missing link to translation")
        home = pages[ROOT / ("README.md" if en else "README.cn.md")][1]
        check(str(path.relative_to(ROOT)) in LINK.findall(home),
              f"{path.name}: not in navigation")
        if path.name.startswith(("taffish.", "app-developer-guide.", "taf-app-curation-guide.")):
            preview = "taf publish --release --dry-run"
            commands = [line.strip() for block in code(text, "sh") for line in block]
            check(preview in commands, f"{path.name}: preview a source release by default")
            if path.name.startswith("app-developer-guide."):
                publish = preview.replace("--dry-run", "--yes")
                check(publish in commands and preview in commands[:commands.index(publish)],
                      f"{path.name}: preview and publish with the same release options")
                check("`--build`" in prose, f"{path.name}: explain the optional wrapper build")
            if path.name.startswith("taf-app-curation-guide."):
                app_readme(text, path.name, preview)
        if path.name.startswith(("mcp-clients.", "taffish-mcp.")):
            for example in snippets(text, "json"):
                servers = json.loads(example).get("mcpServers", {})
                for config in servers.values():
                    check(config["env"]["TAFFISH_MCP_MODE"] == "readonly",
                          f"{path.name}: expected readonly stdio example")
        if path.name.startswith("quick-start."):
            lines = [line for block in code(text, "sh") for line in block
                     if line.startswith("(f=$(mktemp)")]
            check(len(lines) == 2 and all(
                f"{base}/v{VERSION}/install/{script} " in line and
                line.endswith(f'&& sh "$f" --user --version {VERSION})')
                for line, (base, script) in zip(lines, (
                    ("https://raw.githubusercontent.com/taffish/taffish", "install-taffish.sh"),
                    ("https://gitee.com/taffish-org/taffish/raw", "install-taffish.gitee.sh")))),
                f"{path.name}: pin both installers and packages to {VERSION}")
            for archive in ("darwin-arm64.tar.xz", "linux-amd64.tar.gz"):
                check(f"taffish-{VERSION}-{archive}" in text, f"{path.name}: {archive}")
            installs = [line.split() for blk in code(text, "sh") for line in blk
                        if line.startswith("taf install ") and line.endswith(" augustus")]
            check(len(installs) >= 2 and "--dry-run" in installs[0]
                  and all("--dry-run" not in line for line in installs[1:]),
                  f"{path.name}: preview Augustus before the first install")
        if path.name.startswith("agent-skill."):
            for setting in ("PREFIX", "BIN_DIR", "HOME"):
                check("TAFFISH_INSTALL_" + setting in prose,
                      f"{path.name}: missing installer path setting {setting}")
        if path.name.startswith("taffish-mcp."):
            for field in ("taffish_check_outdated", "interface_catalog.status", "requires_fetch",
                          "structuredContent.args", "executionEligible", "binding.status"):
                check(field in prose, f"{path.name}: missing {field}")
        if path.name.startswith(("troubleshooting.", "system-administration.")):
            check(not re.search(r"\bsudo\s+taf-\S+\s+--\s+--help", text),
                  f"{path.name}: invoking an App as root is not a cache-only operation")
        if path.name.startswith("index-json-spec."):
            try:
                index_contract(text, path.name)
            except (ValueError, TypeError, KeyError) as exc:
                errors.append(f"{path.name}: invalid index example: {exc}")
    for path, (text, _, _) in pages.items():
        if path.name == "README.md":
            peer = ROOT / "README.cn.md"
        elif path.parent.name == "en":
            peer = ROOT / "zh" / path.name.replace(".en.md", ".cn.md")
        else:
            continue
        if peer not in pages:
            continue
        other = pages[peer][0]
        for kind in ("sh", "taf", "toml", "json", "dockerfile", "zsh", "vim"):
            check(code(text, kind) == code(other, kind),
                  f"{path.name}: {kind} translations differ")
        if path.name.startswith("taf-flow-developer-guide."):
            try:
                check(flow_table(text) == flow_table(other), "versions.tsv: translations differ")
            except (ValueError, KeyError) as exc:
                errors.append(f"versions.tsv: missing table or manifest: {exc}")
    print(f"{len(pages)} documents, {n_links} local links, {n_blocks} JSON/TOML/sh blocks")


def wrapper_calls(launcher, tmp, env, taf, guide):
    """Capture final argv, not just shell spelling. No daemon, images or network."""
    work = tmp / "样本 A [1]"
    work.mkdir()
    (Path(env["TAFFISH_USER_HOME"]) / "images/sif").mkdir(parents=True, exist_ok=True)
    for engine in ("docker", "podman", "apptainer", "mksquashfs"):
        stub = work / engine
        stub.write_text("""#!/bin/sh
if [ "$1" = --quiet ]; then shift; fi
case "$1" in
  image) exit 1 ;;
  pull) echo pull-progress; exit "$PULL_STATUS" ;;
  run|exec) printf '%s\\0' "$(basename "$0")" "$@" ;;
  *) exit 9 ;;
esac
""", encoding="utf8")
        stub.chmod(0o700)

    def call(*args, backend="docker", status=0):
        local = dict(env, PATH=str(work) + os.pathsep + env["PATH"],
                     TAFFISH_CONTAINER_BACKEND=backend, PULL_STATUS=str(status))
        return subprocess.run([launcher, *args], cwd=work, env=local, input=b"",
                              timeout=20, capture_output=True)

    for engine, code in (("docker", 37), ("podman", 37), ("apptainer", 1)):
        pull = call("--", "my-tool", "report", backend=engine, status=37)
        check(pull.returncode == code and not pull.stdout and b"pull-progress" in pull.stderr,
              f"{engine}: pull failure {pull.returncode}: {pull.stderr!r}")
    title = ("my-tool", "report", "--title", "'A (B)'")
    preview = call("--compile", *title)
    check(preview.returncode == 0 and b"my-tool report --title 'A (B)'" in preview.stdout,
          "title lost in compiler preview")
    actual = call("--", *title)
    words = actual.stdout.decode().split("\0")
    check(actual.returncode == 0 and b"pull-progress" in actual.stderr
          and f"{work}:{work}" in words and str(work) in words
          and words[-5:] == [*title[:3], "A (B)", ""],
          f"mounts or title changed at receiver: {words!r} / {actual.stderr!r}")
    check(b"my-tool -- my-tool report" in call("--compile", "--", *title).stdout,
          "a launcher separator copied into --compile changes the generated command")

    # Two inline calls below a non-container parent. A conflicting environment
    # value would win at the leaf if the explicit request were dropped.
    child = '[[taf: taf-my-tool-v0.1.0-r1 my-tool report --title "\'A (B)\'" ]]'
    check(child in guide, "inline title example changed")
    dirs = [work, launcher.parent]
    for name, line in (("middle", child), ("outer", "[[taf: taf-middle-v0.1.0-r1 ]]")):
        flow = tmp / name
        taf("new", name, "--flow")
        (flow / "src/main.taf").write_text("<taffish>\n" + line + "\n", encoding="utf8")
        taf("build", cwd=flow)
        dirs.append(flow / "target")
    local = dict(env, PATH=os.pathsep.join([*map(str, dirs), env["PATH"]]),
                 TAFFISH_CONTAINER_BACKEND="docker", PULL_STATUS="0")
    nested = subprocess.run(["taf", "run", "--backend", "podman"], cwd=tmp / "outer",
                            env=local, input=b"", capture_output=True, timeout=30)
    check(nested.returncode == 0 and nested.stdout.startswith(b"podman\0")
          and nested.stdout.endswith(b"my-tool\0report\0--title\0A (B)\0"),
          f"nested backend or quoting: {nested.stdout!r} / {nested.stderr!r}")


def cli_examples(directory, tmp, env):
    def taf(*args, cwd=tmp, failure=None):
        p = subprocess.run([directory / "taf", *args], env=env, cwd=cwd, timeout=20,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True)
        ok = (p.returncode == 0 if not failure else
              p.returncode == 1 and failure in p.stderr)
        check(ok, f"taf {args}: {p.returncode}: {p.stderr.strip()}")
        return p.stdout

    # Only use the local example. No downloaded index, app or manifest.
    index, record = sample_index((ROOT / "en/index-json-spec.en.md").read_text(encoding="utf8"))
    name, key = record["name"], record["version_id"]
    command = record["command"]["name"]
    index_file = tmp / "index.json"
    for full in (False, True):
        if full:
            index["packages"][name]["versions"][key] = record
        index_file.write_text(json.dumps(index), encoding="utf8")
        taf("update", "--user", "--url", index_file)
        for target in (name, command, f"{command}-v{key}"):
            data = json.loads(taf("info", "--json", target))
            check(data["version_id"] == key and data["command"]["name"] == command,
                  f"{target}: unexpected selection")
    matches = json.loads(taf("search", "sequence-search", "--compact", "--json"))
    check(len(matches) == 1 and matches[0]["name"] == name
          and "meta.category" in matches[0]["matched_fields"], "search by task")

    # Recreate the three releases in Quick Start, independently of today's Hub.
    versions = {}
    for version, release in (("0.30.8", 1), ("0.30.8", 2), ("0.30.9", 1)):
        vid = f"{version}-r{release}"
        versions[vid] = dict(name="gget", command={"name": "taf-gget"},
                             version_id=vid, version=version, release=release)
    index["packages"]["gget"] = dict(name="gget", command={"name": "taf-gget"},
                                     latest="0.30.9-r1", versions=versions)
    index["commands"]["taf-gget"] = dict(package="gget", version="0.30.9-r1")
    # A synthetic task match for the CLI and MCP examples, absent from names.
    qc = dict(name="demo", version="1", release=1, version_id="1-r1",
              command={"name": "taf-demo"}, meta={"keywords": ["quality control"]})
    index["packages"]["demo"] = dict(name="demo", latest="1-r1", command=qc["command"],
                                     versions={"1-r1": qc})
    index["commands"]["taf-demo"] = dict(package="demo", version="1-r1")
    # Select an older record whose literal lowercase v is not the tag prefix.
    literal = dict(name="literal", command={"name": "taf-literal"},
                   version="v1.0", version_id="v1.0-r1", release=1)
    newer = dict(literal, version="v2.0", version_id="v2.0-r1")
    index["packages"]["literal"] = dict(
        name="literal", latest="v2.0-r1", command=literal["command"],
        versions={"v1.0-r1": literal, "v2.0-r1": newer})
    index["commands"]["taf-literal"] = dict(package="literal", version="v2.0-r1")
    index_file.write_text(json.dumps(index), encoding="utf8")
    taf("update", "--user", "--url", index_file)
    for selector in (("literal", "vv1.0-r1"), ("taf-literal-vv1.0-r1",)):
        record = json.loads(taf("info", "--compact", "--json", *selector))
        check(record["version_id"] == "v1.0-r1" and record["latest"] == "v2.0-r1"
              and record["selector"] == "vv1.0-r1", f"literal version prefix: {selector}")
    selected = json.loads(taf("info", "gget", "0.30.8", "--compact", "--json"))
    repeat = json.loads(taf("info", "gget", selected["selector"], "--json"))
    check(selected["latest"] == "0.30.9-r1"
          and selected["version_id"] == repeat["version_id"] == "0.30.8-r2",
          "upstream version and exact selector must select the same revision")
    matches = json.loads(taf("search", "quality control", "--limit", "3", "--compact", "--json"))
    check(len(matches) == 1 and matches[0]["name"] == "demo"
          and matches[0]["matched_fields"] == ["meta.keywords"], "search by keyword")

    guide = (ROOT / "en/flow-dependencies.en.md").read_text(encoding="utf8")
    counter = next(s for s in snippets(guide, "taf") if "::(@:)count::" in s)
    compiled = subprocess.run([directory / "taffish", "--", "@count:", "sample A", "", "@:"],
                              input=counter, text=True, check=True, env=env, cwd=tmp,
                              capture_output=True, timeout=20)
    check("--count 3 'sample A' ''" in compiled.stdout, "Flow argument block lost a value")
    mixed = guide.split('<a id="mixed-calls">')[1]
    flow = tmp / "compare"
    taf("new", flow.name, "--flow")
    manifest = flow / "taffish.toml"
    with manifest.open("a", encoding="utf8") as out:
        out.write("\n# 样本 A [1]\n" + snippets(mixed, "toml")[0])
    (flow / "src/main.taf").write_text(snippets(mixed, "taf")[0], encoding="utf8")
    for _ in range(2):
        before = manifest.stat()
        taf("build", cwd=flow)
        taf("check", cwd=flow)
        after = manifest.stat()
        check((before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns)
              and "样本 A [1]" in manifest.read_text(encoding="utf8"),
              "an already synchronized UTF-8 manifest should be untouched")
        deps = tomllib.loads(manifest.read_text(encoding="utf8"))["dependencies"]
        check(sorted(deps["taf-fastqc"]) == ["0.12.1-r1", "latest"],
              "Flow rebuild lost the default or the pinned call")
    preview = taf("compile", cwd=flow)
    for launcher in ("taf-fastqc-v0.12.1-r1", "taf-fastqc"):
        check(f"{launcher} --compile fastqc --version >" in preview,
              f"{launcher}: check argument forwarding in the mixed Flow")
    print("Checked metadata search, exact release selection and repeated Flow builds")
    # Remove one dependency in our private fixture; the other is inferred again.
    manifest.write_text(manifest.read_text(encoding="utf8").replace(
        '["0.12.1-r1", "latest"]', '"latest"'), encoding="utf8")
    before = manifest.stat()
    taf("build", cwd=flow)
    rewritten = manifest.read_text(encoding="utf8")
    check(before.st_ino != manifest.stat().st_ino and "样本 A [1]" in rewritten
          and sorted(tomllib.loads(rewritten)["dependencies"]["taf-fastqc"]) ==
          ["0.12.1-r1", "latest"], "changed dependencies require a UTF-8 replacement")

    stream = tmp / "stream-test"
    taf("new", stream.name, "--tool")
    (stream / "src/main.taf").write_text("<shell>\ncat\nprintf '\\376\\000' >&2\n",
                                          encoding="utf8")
    payload = b"\x00A\xff\r\nB\x00"
    pipe = subprocess.run([directory / "taf", "run"], input=payload, cwd=stream,
                          env=env, timeout=20, capture_output=True)
    check(pipe.returncode == 0 and pipe.stdout == payload and pipe.stderr == b"\xfe\x00",
          f"binary stream mismatch: {pipe.stdout!r} / {pipe.stderr!r}")

    # An image reference does not supply a Dockerfile. Refuse engine calls
    # even if a future CLI accidentally tries a build.
    app = tmp / "my-tool"
    image = "ghcr.io/taffish/my-tool:0.1.0-r1"
    taf("new", app.name, "--tool", "--image", image)
    config = app / "taffish.toml"
    text = config.read_text(encoding="utf8")
    check("dockerfile" not in tomllib.loads(text)["container"], "unexpected Dockerfile")
    config.write_text(text.replace('"TODO"', '"my-tool"').replace(
        '"TODO --help"', '"my-tool --help"'), encoding="utf8")
    guide = (ROOT / "en/taf-script-tutorial.en.md").read_text(encoding="utf8")
    fragments = snippets(guide, "taf")
    forward = next(s for s in fragments if image in s and "my-tool ::*ARGV*::" in s)
    fixed, = (s for s in fragments if image in s and "my-tool --input ::input::" in s)
    calls = snippets(guide.split(fixed, 1)[1], "sh")
    check(any("--input sample.fa" in b for b in calls)
          and all("-- --help" not in b for b in calls), "fixed interface needs --input")
    launcher = app / "target/taf-my-tool-v0.1.0-r1"
    for source, option, expected in (
            (forward, ["--help"], "my-tool --help"),
            (fixed, ["--input", "sample.fa"], "my-tool --input sample.fa --output result.txt --threads 4")):
        (app / "src/main.taf").write_text(source, encoding="utf8")
        taf("check", cwd=app)
        check(expected in taf("compile", "--", *option, cwd=app), "working project preview")
        taf("build", cwd=app)
        preview = subprocess.run([launcher, "--compile", *option], cwd=app,
                                 env=dict(env, TAFFISH_CONTAINER_BACKEND="docker"),
                                 check=True, text=True, capture_output=True, timeout=20)
        check(expected in preview.stdout and all(f"{d}:{d}" in preview.stdout for d in (tmp, app)),
              "frozen wrapper preview differs from tutorial")
        if source == forward and forward.strip() == f"<taf-app:container:{image}>\nmy-tool ::*ARGV*::":
            wrapper_calls(launcher, tmp, env, taf, guide)
        elif source == forward:
            check(False, "review the changed wrapper fixture before running it")
    sif = subprocess.run([launcher, "--compile", "--input", "sample.fa"], cwd=app,
                         env=dict(env, TAFFISH_CONTAINER_BACKEND="apptainer"),
                         check=True, text=True, capture_output=True, timeout=20)
    check(all(part in sif.stdout for part in ("taffish_sif_name=", "taffish_pull_ref=",
                                             "--no-home", "--bind", f"{tmp}:{tmp}")),
          "check SIF cache fields and explicit home bind")
    taf("compile", "--", "--help", cwd=app, failure="Required argument input is missing")
    for flag in ("--image", "--all"):
        taf("build", flag, "--backend", "docker", cwd=app, failure="[container].dockerfile")
    taf("install", "--user", "--dry-run", "--from", app)
    taf("install", "--user", "--from", app)
    installed = json.loads(taf("which", "--user", "--json", app.name))
    check(installed["command_exists"] and installed["artifact_name"] == launcher.name,
          "temporary installation missing")
    taf("install", "--user", "--dry-run", "--from", app, failure="already installed")
    # Keep the private installation above, then supply a matching Index for MCP.
    for key in ("my-tool", "stream-test"):
        rec = dict(name=key, version="0.1.0", release=1, version_id="0.1.0-r1",
                   command={"name": f"taf-{key}"})
        index["packages"][key] = dict(
            name=key, latest=rec["version_id"], command=rec["command"],
            versions={rec["version_id"]: rec})
        index["commands"][f"taf-{key}"] = dict(package=key, version=rec["version_id"])
    taf("install", "--user", "--from", stream)
    index_file.write_text(json.dumps(index), encoding="utf8")
    taf("update", "--user", "--url", index_file)
    print("Checked index lookups, launcher previews, build errors and repeat installation")


def compile_all(directory, tmp, env):
    count = 0
    for path in [*ROOT.glob("README*.md"), *ROOT.glob("*/*.md")]:
        for n, source in enumerate(snippets(path.read_text(encoding="utf8"), "taf"), 1):
            # Supply placeholder values for the named and positional inputs
            # used in these examples. Only the compiler reads the fragments.
            args = []
            for prefix, key in re.findall(r"!\((--[\w-]*)(?:/[^)]*)?\)([\w-]+)", source):
                args.extend(["--" + key if prefix == "--" else prefix, "sample"])
            args.extend(["sample"] * len(set(re.findall(r"::\$(\d+)::", source))))
            result = subprocess.run([directory / "taffish", "--", *args], input=source,
                                    env=env, cwd=tmp, text=True, capture_output=True, timeout=20)
            syntax = subprocess.run(["/bin/sh", "-n"], input=result.stdout, cwd=tmp,
                                    env=env, text=True, capture_output=True, timeout=10)
            check(result.returncode == syntax.returncode == 0 and result.stdout.strip(),
                  f"{path.name}: TAF snippet {n}: {result.stderr} {syntax.stderr}")
            count += 1
    print(f"Checked {count} TAF snippets and generated shell syntax (no execution)")


def examples(directory, tmp):
    stubs = tmp / "engines"
    stubs.mkdir()
    for backend in ("docker", "podman", "apptainer"):
        (stubs / backend).symlink_to("/usr/bin/false")
    env = {"PATH": os.pathsep.join((str(stubs), str(directory), os.defpath)),
           "HOME": str(tmp), "TAFFISH_USER_HOME": str(tmp / "user"),
           "TAFFISH_SYSTEM_HOME": str(tmp / "system"),
           "TAFFISH_SYSTEM_BIN_DIR": str(tmp / "shared-bin"),
           "TAFFISH_MCP_MODE": "readonly", "TMPDIR": str(tmp),
           "TAFFISH_LANGUAGE": "en", "GIT_ALLOW_PROTOCOL": "file"}
    for binary in ("taf", "taffish", "taffish-mcp"):
        result = subprocess.run([directory / binary, "--version"], check=True, cwd=tmp,
                                env=env, text=True, capture_output=True, timeout=20)
        check(result.stdout.split() == [binary, VERSION],
              f"{binary}: expected {VERSION}, got {result.stdout.strip()!r}")
    if errors:
        return
    compile_all(directory, tmp, env)
    cli_examples(directory, tmp, env)
    for locale, suffix in (("en", "en"), ("zh", "cn")):
        folder = ROOT / locale
        def blocks(guide):
            return snippets((folder / f"{guide}.{suffix}.md").read_text(encoding="utf8"), "taf")

        tutorial = blocks("taf-script-tutorial")
        flow = blocks("flow-dependencies")
        cases = [
            (tutorial, "hello, ::name::", ["--name", "Alice"], 'echo "hello, Alice"'),
            (tutorial, "output: ::output::", ["in", "--output", "out"], 'echo "output: out"'),
            (tutorial, "output: ::$2::", ["a file", "b file"], 'echo "output: b file"'),
            (tutorial, "output: ::$2::", ["a file"], None),
            (tutorial, "out/::sample::", [], 'echo "out/SRR000001"'),
            (tutorial, "out-@{sample}", [], 'echo "out-demo"'),
            (blocks("app-developer-guide"), "my-tool --threads ::", ["-i", "a file"],
             'my-tool --threads 4 --input "a file"'),
            (blocks("taffish"), 'echo "input: ::!', ["-i", "sample"], 'echo "input: sample"'),
            (flow, "taf-contract-demo-v", [], "--compile --count 3 >"),
            (flow, "taf-contract-demo-v", ["@count:", "--quiet", "@:"],
             "--compile --count 3 --quiet >"),
        ]
        for fragments, token, args, expected in cases:
            source, = (s for s in fragments if token in s)
            demo = tmp / "example.taf"
            demo.write_text(source, encoding="utf8")
            result = subprocess.run([directory / "taffish", demo, *args], env=env, cwd=tmp,
                                    text=True, capture_output=True, timeout=20)
            ok = (result.returncode == 1 and "$2" in result.stderr
                  and "line 4, column 15" in result.stderr if expected is None else
                  result.returncode == 0 and expected in result.stdout)
            check(ok, f"{locale}: {token} {args}: unexpected compiler result")
    text = (ROOT / "en/taffish-mcp.en.md").read_text(encoding="utf8")
    help_args, = (json.loads(b) for b in snippets(text, "json") if '"topic"' in b)
    requests = [
        ("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                        "clientInfo": {"name": "docs", "version": "1"}}),
        ("notifications/initialized", {}),
        ("tools/list", {}),
        ("tools/call", {"name": "taffish_get_version", "arguments": {}}),
        ("tools/call", {"name": "taffish_get_help", "arguments": help_args}),
        ("tools/call", {"name": "taffish_get_help", "arguments": {
            key: value for key, value in help_args.items() if key != "section"}}),
        ("tools/call", {"name": "taffish_list_history", "arguments": {"scope": "system"}}),
        ("tools/call", {"name": "taffish_check_outdated",
                        "arguments": {"target": "my-tool", "scope": "user"}}),
    ]

    def exchange(batch):
        lines = []
        for i, (method, params) in enumerate(batch):
            msg = dict(jsonrpc="2.0", method=method, params=params)
            if method != "notifications/initialized":
                msg["id"] = i
            lines.append(json.dumps(msg))
        rpc = subprocess.run([directory / "taffish-mcp"], cwd=tmp, env=env, timeout=30,
                             input="\n".join(lines) + "\n", text=True, capture_output=True, check=True)
        return {msg["id"]: msg["result"] for msg in map(json.loads, rpc.stdout.splitlines())}

    replies = exchange(requests)
    tools = {tool["name"] for tool in replies[2]["tools"]}
    version = replies[3]["structuredContent"]
    check({"taffish_get_app_interface", "taffish_plan_invocation"} <= tools
          and tools.isdisjoint({"taffish_install_app", "taffish_start_approved_run"}),
          "unexpected read-only tools")
    check(version["mode"] == "readonly" and not version["execution_enabled"]
          and not version["management_enabled"], "wrong mode")
    for i, label in ((4, "named section"), (5, "whole topic")):
        page = replies[i]["structuredContent"]
        check(page.get("nextOffset") == help_args["limit"],
              f"offline help ({label}): {page.get('error', 'unexpected page size')}")
    history = replies[6]["structuredContent"]
    check(history.get("ok") is False and history.get("error", {}).get("kind") == "business-error",
          "expected refusal for a system history request")
    status = replies[7]["structuredContent"]
    check(status.get("ok") and status["items"][0]["status"] == "local_project"
          and any(item["name"] == "my-tool" and item["version_id"] == "0.1.0-r1"
                  and item["status"] == "unavailable" and item["reason"] == "private"
                  and {"active", "recommended", "cached", "requires_fetch"} <= item.keys()
                  for item in status["interfaces"]), "check software and per-version help separately")
    preview, = (json.loads(b) for b in snippets(text, "json") if '"source"' in b)
    cases = [(name, args) for name in ("my-tool", "stream-test") for args in (None, [], [""])]
    calls = [("tools/call", {"name": "taffish_compile_app_invocation",
                             "arguments": dict(target=name, scope="user",
                                               **({} if args is None else {"args": args}))})
             for name, args in cases]
    compiled = exchange(requests[:2] + calls)
    for i, (name, args) in enumerate(cases, 2):
        body = compiled[i]["structuredContent"]
        check(body.get("args") == (args or []) and body.get("executed") is False and
              body.get("compiled") is (name == "stream-test")
              and body.get("app_option_validity") == "unknown",
              f"MCP {name} args={args!r}: {str(body)[:380]}")
    search, = (json.loads(b) for b in snippets(text, "json") if '"query"' in b)

    def compile_request(**args):
        return ("tools/call", {"name": "taffish_compile_source", "arguments": args})

    # Compare each page with an independent full preview. Do not run the shell.
    full = {k: v for k, v in preview.items() if k != "limit"}
    result = exchange(requests[:2] + [
        compile_request(**full), compile_request(**dict(preview, args=[])),
        ("tools/call", {"name": "taffish_search_apps", "arguments": search}),
    ])
    missing = result[3]["structuredContent"]
    check(result[3]["isError"] and not missing["ok"] and "$1" in missing["error"]["message"],
          "missing input should fail before preview")
    page = result[4]["structuredContent"]
    check([row["name"] for row in page["matches"]] == ["demo"]
          and page["nextOffset"] is None, "MCP task search differs from the CLI")
    shell = result[2]["structuredContent"]["shell"]
    check('cat "demo reads.txt"' in shell, "the preview should preserve one filename")
    digest = hashlib.sha256(shell.encode()).hexdigest()
    size = preview["limit"]
    offsets = range(0, len(shell), size)
    pages = exchange(requests[:2] + [
        compile_request(**preview, **({"offset": off, "shellSha256": digest} if off else {}))
        for off in offsets])
    for i, off in enumerate(offsets, 2):
        part = pages[i]["structuredContent"]
        end = off + size
        check(part["ok"] and part["offset"] == off and part["shellSha256"] == digest
              and part["shellPart"] == shell[off:end] and part["bytes"] == len(shell.encode())
              and part["nextOffset"] == (end if end < len(shell) else None),
              f"invalid shell preview at offset {off}")
    print(f"Checked {len(offsets)} MCP preview pages against the full shell")
    print(f"Checked {VERSION} commands, bilingual compiler examples and read-only MCP")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin-dir", type=Path)
    opts = parser.parse_args()
    audit()
    if opts.bin_dir and not errors:
        with tempfile.TemporaryDirectory(prefix="docs-check-") as temp:
            examples(opts.bin_dir.resolve(), Path(temp).resolve())
    if errors:
        raise SystemExit("\n".join(errors))
