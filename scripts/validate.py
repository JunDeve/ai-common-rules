#!/usr/bin/env python3
"""Structural checks for the ai-common-rules plugin.

This repository ships markdown and JSON, so nothing here compiles and there is
no test suite to catch a mistake. What does break is structural: a skill whose
frontmatter stops parsing, a marketplace entry pointing at a path that moved, a
doc linking to a file that was never written, a Korean README that silently
falls behind the English one.

Every check below exists because that class of mistake reached master at least
once. Run with no arguments from the repository root.
"""

import json
import re
import sys
from pathlib import Path

# The Windows console defaults to cp949 here, which cannot encode the em dashes
# these files are full of.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
failures: list[str] = []
checks_run = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global checks_run
    checks_run += 1
    if ok:
        print(f"  ok    {label}")
    else:
        print(f"  FAIL  {label}" + (f" -- {detail}" if detail else ""))
        failures.append(label)


def load_json(rel: str):
    path = ROOT / rel
    if not path.exists():
        check(f"{rel} exists", False)
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        check(f"{rel} parses", False, str(exc))
        return None
    check(f"{rel} parses", True)
    return data


print("manifests")
plugin = load_json(".claude-plugin/plugin.json")
market = load_json(".claude-plugin/marketplace.json")

hooks_path = ROOT / "hooks" / "hooks.json"
if hooks_path.exists():
    hooks = load_json("hooks/hooks.json")
    if hooks is not None:
        check("hooks/hooks.json has a top-level 'hooks' object", isinstance(hooks.get("hooks"), dict))
        for event, groups in hooks.get("hooks", {}).items():
            for i, group in enumerate(groups):
                for j, h in enumerate(group.get("hooks", [])):
                    check(
                        f"hooks.json {event}[{i}].hooks[{j}] declares command",
                        bool(h.get("command")),
                        str(h),
                    )
                    # A script referenced via ${CLAUDE_PLUGIN_ROOT}/... in args
                    # has to actually exist, or the hook silently no-ops.
                    for arg in h.get("args", []):
                        if arg.startswith("${CLAUDE_PLUGIN_ROOT}/"):
                            rel = arg[len("${CLAUDE_PLUGIN_ROOT}/"):]
                            check(f"hooks.json {event}[{i}].hooks[{j}] script exists: {rel}", (ROOT / rel).exists())

        # Every deny rule must keep a bare `exit 2` entry. Entries that run a
        # script (node, python) fail open when the interpreter is missing: the
        # spawn error is non-blocking, so the call would go through unchecked.
        # Claude Code does not load a CLAUDE.md at a plugin's root, so the
        # harness only reaches a session through the SessionStart hook. Without
        # this wiring the rules silently never apply.
        harness = ROOT / "CLAUDE.md"
        if harness.exists():
            start_hooks = [
                h for g in hooks.get("hooks", {}).get("SessionStart", []) for h in g.get("hooks", [])
            ]
            check(
                "hooks.json SessionStart injects CLAUDE.md (a plugin's root CLAUDE.md is not loaded)",
                any(any("inject_harness.cjs" in a for a in h.get("args", [])) for h in start_hooks),
            )
            # Hook output is capped at 10,000 characters; the injector adds a
            # header and checklist reminder of up to about 700. Over the cap, Claude Code replaces the text
            # with a 2,000-character preview and tells Claude nothing more.
            size = len(harness.read_text(encoding="utf-8"))
            check(
                f"CLAUDE.md fits the 10,000-character hook cap with room for the header ({size} chars)",
                size <= 9_200,
                f"{size} > 9200; trim CLAUDE.md or move rules into an on-demand file",
            )

        # PowerShell is a separate tool and the default shell on Windows. A
        # Bash-only matcher leaves every PowerShell call outside the rules.
        matchers = {g.get("matcher") for g in hooks.get("hooks", {}).get("PreToolUse", [])}
        check(
            "hooks.json PreToolUse: a PowerShell group exists whenever a Bash group does",
            "Bash" not in matchers or "PowerShell" in matchers,
            f"matchers: {sorted(m for m in matchers if m)}",
        )
        for i, group in enumerate(hooks.get("hooks", {}).get("PreToolUse", [])):
            rules = {h["if"] for h in group.get("hooks", []) if h.get("if")}
            fail_closed = {
                h["if"] for h in group.get("hooks", [])
                if h.get("if") and h.get("command") == "exit 2" and not h.get("args")
            }
            check(
                f"hooks.json PreToolUse[{i}]: every deny rule has a dependency-free `exit 2` entry",
                rules == fail_closed,
                f"missing for: {sorted(rules - fail_closed)}",
            )

if plugin and market:
    entries = {p["name"]: p for p in market.get("plugins", [])}
    check(
        "marketplace lists this plugin",
        plugin["name"] in entries,
        f"{plugin['name']} not in {sorted(entries)}",
    )

    # A marketplace entry may carry its own version. When it does and it
    # disagrees with plugin.json, Claude Code resolves updates against one of
    # them and reports the other, so the two must agree.
    self_entry = entries.get(plugin["name"], {})
    if "version" in self_entry:
        check(
            "marketplace entry version matches plugin.json",
            self_entry["version"] == plugin["version"],
            f"{self_entry['version']} vs {plugin['version']}",
        )

    # Every dependency has to resolve inside this marketplace. A bare-name
    # dependency pointing at nothing fails at install time on the user's
    # machine, not here, unless this check catches it.
    for dep in plugin.get("dependencies", []):
        name = dep if isinstance(dep, str) else dep["name"]
        if isinstance(dep, dict) and dep.get("marketplace"):
            continue  # cross-marketplace, resolved elsewhere by design
        check(f"dependency {name!r} resolves in this marketplace", name in entries)

    for name, entry in entries.items():
        src = entry.get("source")
        if isinstance(src, str):
            check(f"source path exists for {name!r}", (ROOT / src).exists(), src)

print("\npython scripts")
import py_compile
import tempfile

for py in sorted(ROOT.rglob("*.py")):
    if ".git" in py.parts:
        continue
    with tempfile.TemporaryDirectory() as tmp:
        try:
            py_compile.compile(str(py), cfile=str(Path(tmp) / "out.pyc"), doraise=True)
            check(f"{py.relative_to(ROOT).as_posix()} compiles", True)
        except py_compile.PyCompileError as exc:
            check(f"{py.relative_to(ROOT).as_posix()} compiles", False, str(exc))

print("\nskills")
skill_dirs = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()) if (ROOT / "skills").is_dir() else []
check("skills/ has at least one skill", bool(skill_dirs))

# `allowed-tools` PRE-APPROVES tools for the turn that invokes a skill: they run
# without a permission prompt. It restricts nothing. Restricting is
# `disallowed-tools`, which removes tools from the pool while the skill is
# active (Claude Code skills docs, "Pre-approve tools for a skill").
# Keep KNOWN_TOOLS in sync with the built-in tools Claude Code exposes.
KNOWN_TOOLS = {
    "Read", "Write", "Edit", "NotebookEdit", "Bash", "PowerShell", "Glob", "Grep",
    "WebFetch", "WebSearch", "Task", "TodoWrite",
}
# Pre-approving these without a pattern skips the permission prompt for every
# call, which defeats the approval workflow the rest of this repo enforces.
APPROVAL_GATED = {"Bash", "PowerShell", "Write", "Edit", "NotebookEdit"}
TOOL_TOKEN = re.compile(r"([A-Za-z_]\w*)(\([^)]*\))?")


def tool_field(fm: str, field: str):
    """(present, [(tool, pattern-or-None)]) for an inline tools field."""
    line = re.search(rf"^{field}:[ \t]*(.*)$", fm, re.M)
    if not line:
        return False, []
    return True, [(m.group(1), m.group(2)) for m in TOOL_TOKEN.finditer(line.group(1))]


for d in skill_dirs:
    md = d / "SKILL.md"
    if not md.exists():
        check(f"{d.name}/SKILL.md exists", False)
        continue
    text = md.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        check(f"{d.name} frontmatter parses", False, "no --- delimited block at top of file")
        continue
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
    desc = re.search(r"^description:\s*(\S.*)$", fm, re.M)
    check(f"{d.name} declares name", bool(name))
    check(f"{d.name} declares description", bool(desc))
    if name:
        # The skill is invoked as /<name>, so a name that disagrees with the
        # directory makes the docs wrong in a way nothing else surfaces.
        check(
            f"{d.name} name matches directory",
            name.group(1) == d.name,
            f"frontmatter says {name.group(1)!r}",
        )

    for field in ("allowed-tools", "disallowed-tools"):
        present, toks = tool_field(fm, field)
        if not present:
            continue
        check(f"{d.name} {field} is an inline list", bool(toks), "write 'A, B', not a YAML list")
        unknown = [t for t, _ in toks if t not in KNOWN_TOOLS]
        check(f"{d.name} {field} only names known tools", not unknown, f"unknown: {unknown}")

    present, toks = tool_field(fm, "allowed-tools")
    if present:
        blanket = sorted({t for t, pat in toks if t in APPROVAL_GATED and pat is None})
        check(
            f"{d.name} allowed-tools does not blanket-approve Bash/PowerShell/Write/Edit",
            not blanket,
            f"{blanket} would skip the permission prompt on every call; drop them or use a Bash(...) pattern",
        )

print("\ndocument links")
md_files = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts]
link_re = re.compile(r"\[[^\]]*\]\((?!https?://|#)([^)]+?\.md)(?:#[^)]*)?\)")
for p in md_files:
    for target in link_re.findall(p.read_text(encoding="utf-8")):
        rel = p.parent / target
        check(
            f"{p.relative_to(ROOT).as_posix()} -> {target}",
            rel.exists(),
            "target missing",
        )

print("\ntranslation parity")
en, ko = ROOT / "README.md", ROOT / "README.ko.md"
if en.exists() and ko.exists():
    heading = re.compile(r"^#{2,3} ", re.M)
    n_en = len(heading.findall(en.read_text(encoding="utf-8")))
    n_ko = len(heading.findall(ko.read_text(encoding="utf-8")))
    # Not a translation quality check — it catches a section added to one
    # README and forgotten in the other, which is how they drifted before.
    check(
        "README.md and README.ko.md have the same section count",
        n_en == n_ko,
        f"English {n_en}, Korean {n_ko}",
    )
else:
    check("both READMEs exist", False)

print(f"\n{checks_run - len(failures)}/{checks_run} passed")
if failures:
    print("\nfailed:")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)
