#!/usr/bin/env python3
"""Validate AI agent role files, their playbooks and the roster. Optionally compare them with an install folder.

Python standard library only. It reads. It never writes to the install folder or anywhere else.

Examples:
    python3 validate_roles.py --roles team/agents
    python3 validate_roles.py --roles team/agents --playbooks team/playbooks --roster team/roster.csv
    python3 validate_roles.py --roles team/agents --dry-run --install-dir <project>/.claude/agents
    python3 validate_roles.py --roles team/agents --roster team/roster.csv --org-chart > org-chart.md

Checks:
  role files   frontmatter has name, description and tools; name equals the file name; every section from the
               agent file template is present; the description carries no example asks.
  playbooks    one per role (warning if missing); every numbered section has a "Done when" line.
  roster       a CSV or Markdown table with one row per role file; model and tools columns agree with the files.
  dry run      each role file against the install folder, by sha256, in six states: new, updated, unchanged,
               refused, hand-edited, orphaned. Your installer records what it wrote in a manifest file
               (default .roles-manifest.json: {"file.md": "<sha256>"}) in the install folder. Without a manifest,
               any existing file that differs from its source counts as refused.

  org chart    with --org-chart, print a Mermaid flowchart of reporting lines built from the roster, grouped by team.
               A manager not in the roster is drawn as an outside box (warning). A reporting loop is an error.

Exit code 1 if there is any error, else 0.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import pathlib
import re
import sys

REQUIRED_SECTIONS = [
    "When to use (examples)", "Title and place in the team", "Mission", "Owns", "Does not own", "Reads first",
    "How it works", "Outputs and where they go", "Cadence", "KPIs", "Needs a human's yes for", "Hand-offs",
    "Quality checks", "Hard rules",
]
REQUIRED_KEYS = ["name", "description", "tools"]
ID_COLUMNS = ("role", "name", "id", "role id", "role-id")

MEMBER = "talent-operations-agent"


def load_profile(path, member=MEMBER):
    """Key: value facts from the crew profile and this member's file beside it (.crew/<member>.md).

    A missing folder or file gives an empty dict, so the script runs the same with no .crew/ at all.
    Only plain keys are read; secrets never belong in these files.
    """
    import os
    facts = {}
    if not path:
        return facts
    folder = os.path.dirname(os.path.abspath(path))
    for p in (path, os.path.join(folder, member + ".md")):
        try:
            with open(p, encoding="utf-8") as fh:
                for line in fh:
                    m = re.match(r"^([a-z][a-z0-9_]*):[ \t]*(.*?)\s*$", line)
                    if m and m.group(2):
                        facts[m.group(1)] = m.group(2)
        except (OSError, UnicodeDecodeError):
            continue
    return facts


def _pick(cli, facts, key, cast, default):
    """Command-line value first, then the profile key, then the built-in default."""
    if cli is not None:
        return cli
    try:
        return cast(facts[key])
    except (KeyError, ValueError, TypeError):
        return default

def frontmatter(text: str) -> dict:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def tool_set(value: str) -> set[str]:
    return {t.strip().lower() for t in re.split(r"[,;]", value or "") if t.strip()}


def sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_role(path: pathlib.Path, errors: list, warnings: list) -> dict:
    text = path.read_text(encoding="utf-8")
    fm = frontmatter(text)
    rel = path.name
    if not fm:
        errors.append(f"{rel}: no frontmatter block")
    for key in REQUIRED_KEYS:
        if not fm.get(key):
            errors.append(f"{rel}: frontmatter is missing '{key}'")
    if fm.get("name") and fm["name"] != path.stem:
        errors.append(f"{rel}: name '{fm['name']}' does not match the file name '{path.stem}'")
    headings = {h.strip() for h in re.findall(r"^## (.+)$", text, re.M)}
    for sec in REQUIRED_SECTIONS:
        if sec not in headings:
            errors.append(f"{rel}: missing section '## {sec}'")
    desc = fm.get("description", "")
    if re.search(r"\bfor example\b|\be\.g\.|“|\\\"", desc, re.I):
        warnings.append(f"{rel}: the description seems to hold examples; move them to '## When to use (examples)'")
    return fm


def find_playbook(playbooks: pathlib.Path, role: str) -> pathlib.Path | None:
    for cand in (playbooks / f"{role}.md", playbooks / role / "SKILL.md", playbooks / role / "playbook.md"):
        if cand.is_file():
            return cand
    return None


def check_playbook(path: pathlib.Path, errors: list) -> None:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^## (?=\d+\.)", text, flags=re.M)[1:]
    if not parts:
        errors.append(f"{path.name}: playbook has no numbered '## 1. <job>' sections")
    for part in parts:
        title = part.splitlines()[0].strip()
        if not re.search(r"done when", part, re.I):
            errors.append(f"{path.name}: section '{title}' has no 'Done when' line")


def read_roster(path: pathlib.Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".csv":
        rows = list(csv.DictReader(io.StringIO(text)))
    else:
        lines = [l.strip() for l in text.splitlines() if l.strip().startswith("|")]
        if len(lines) < 2:
            return []
        cells = lambda l: [c.strip() for c in l.strip("|").split("|")]
        header = cells(lines[0])
        rows = [dict(zip(header, cells(l))) for l in lines[2:]]
    return [{(k or "").strip().lower(): (v or "").strip().strip("`") for k, v in r.items()} for r in rows]


def check_roster(path: pathlib.Path, roles: dict, errors: list, warnings: list) -> None:
    rows = read_roster(path)
    if not rows:
        errors.append(f"{path.name}: no rows found")
        return
    id_col = next((c for c in ID_COLUMNS if c in rows[0]), None)
    if not id_col:
        errors.append(f"{path.name}: no role id column (one of: {', '.join(ID_COLUMNS)})")
        return
    seen = {}
    for r in rows:
        rid = r.get(id_col, "")
        if rid in seen:
            errors.append(f"{path.name}: role '{rid}' has more than one row")
        seen[rid] = r
    for rid in roles:
        if rid not in seen:
            errors.append(f"{path.name}: no row for role file '{rid}.md'")
    for rid in seen:
        if rid not in roles:
            errors.append(f"{path.name}: row '{rid}' has no role file")
    for rid, fm in roles.items():
        r = seen.get(rid)
        if not r:
            continue
        if "model" in r and fm.get("model") and r["model"].lower() != fm["model"].lower():
            warnings.append(f"drift: {rid}: roster model '{r['model']}' but file model '{fm['model']}'")
        if "tools" in r and fm.get("tools") and tool_set(r["tools"]) != tool_set(fm["tools"]):
            warnings.append(f"drift: {rid}: roster tools differ from the file's tools")


def _key(value: str) -> str:
    return " ".join((value or "").lower().replace("-", " ").split())


def org_chart(rows: list[dict], errors: list, warnings: list) -> str:
    """Mermaid flowchart text for the roster's reporting lines. Managers match a role id or a title."""
    def col(row, *names):
        for n in names:
            for k, v in row.items():
                if _key(k) == n:
                    return (v or "").strip()
        return ""
    roles = [{"id": col(row, "role", "id", "name"), "title": col(row, "title"), "team": col(row, "team", "dept", "department"),
              "boss": col(row, "reports to", "reports_to", "manager")} for row in rows]
    roles = [role for role in roles if role["id"]]
    by_key = {}
    for r in roles:
        by_key[_key(r["id"])] = r["id"]
        if r["title"]:
            by_key[_key(r["title"])] = r["id"]
    node = lambda s: "n_" + "".join(ch if ch.isalnum() else "_" for ch in s.lower())
    label = lambda s: s.replace('"', "'")
    lines, outside, edges, parent = ["flowchart TD"], {}, [], {}
    for r in roles:
        if r["boss"]:
            target = by_key.get(_key(r["boss"]))
            if target is None:
                outside.setdefault(r["boss"], node("x_" + r["boss"]))
                warnings.append(f"{r['id']}: manager '{r['boss']}' is missing from the roster (drawn as an outside box)")
                edges.append((outside[r["boss"]], node(r["id"])))
            else:
                parent[r["id"]] = target
                edges.append((node(target), node(r["id"])))
    for rid in parent:
        seen, cur = {rid}, parent.get(rid)
        while cur:
            if cur in seen:
                errors.append(f"{rid}: reporting loop through {cur}")
                break
            seen.add(cur)
            cur = parent.get(cur)
    for boss, nid in sorted(outside.items()):
        lines.append(f'    {nid}["{label(boss)} (outside roster)"]')
    teams = {}
    for r in roles:
        teams.setdefault(r["team"] or "no team", []).append(r)
    for team, members in sorted(teams.items()):
        lines.append(f'    subgraph {node("team_" + team)}["{label(team)}"]')
        for r in members:
            lines.append(f'        {node(r["id"])}["{label(r["title"] or r["id"])}"]')
        lines.append("    end")
    lines += [f"    {a} --> {b}" for a, b in edges]
    return "\n".join(lines)


def dry_run(role_files: list[pathlib.Path], install: pathlib.Path, manifest_name: str) -> dict[str, list[str]]:
    states = {k: [] for k in ("new", "updated", "unchanged", "refused", "hand-edited", "orphaned")}
    manifest = {}
    mpath = install / manifest_name
    if mpath.is_file():
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
    sources = {p.name: p for p in role_files}
    for name, src in sorted(sources.items()):
        dest = install / name
        if not dest.exists():
            states["new"].append(name)
            continue
        current = sha(dest)
        if current == sha(src):
            states["unchanged"].append(name)
        elif name not in manifest:
            states["refused"].append(name)
        elif manifest[name] != current:
            states["hand-edited"].append(name)
        else:
            states["updated"].append(name)
    for name in sorted(manifest):
        if name not in sources and (install / name).exists():
            states["orphaned"].append(name)
    return states


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--roles", help="folder of agent role files (<role-id>.md); profile key roles_dir")
    ap.add_argument("--playbooks", help="folder of playbooks (<role-id>.md or <role-id>/SKILL.md)")
    ap.add_argument("--roster", help="roster as CSV or a Markdown table")
    ap.add_argument("--dry-run", action="store_true", help="compare role files with --install-dir; never writes")
    ap.add_argument("--install-dir", help="where role files are installed")
    ap.add_argument("--manifest-name", default=".roles-manifest.json", help="installer manifest file in --install-dir")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--org-chart", action="store_true", help="print a Mermaid org chart from --roster (needs --roster)")
    ap.add_argument("--profile", default=".crew/profile.md", help="crew profile with project facts (default .crew/profile.md; a missing file is fine)")
    a = ap.parse_args(argv)
    facts = load_profile(a.profile)
    a.roles = _pick(a.roles, facts, "roles_dir", str, None)
    a.playbooks = _pick(a.playbooks, facts, "playbooks_dir", str, None)
    a.roster = _pick(a.roster, facts, "roster", str, None)
    if not a.roles:
        print("--roles is required (or set roles_dir in the crew profile)", file=sys.stderr)
        return 2
    roles_dir = pathlib.Path(a.roles)
    if not roles_dir.is_dir():
        print(f"no such folder: {roles_dir}", file=sys.stderr)
        return 2
    if a.org_chart and not a.roster:
        print("--org-chart needs --roster", file=sys.stderr)
        return 2
    if a.dry_run and not a.install_dir:
        print("--dry-run needs --install-dir", file=sys.stderr)
        return 2
    errors: list[str] = []
    warnings: list[str] = []
    files = sorted(p for p in roles_dir.glob("*.md") if p.name.lower() not in ("readme.md", "roster.md"))
    roles = {p.stem: check_role(p, errors, warnings) for p in files}
    if a.playbooks:
        for rid in roles:
            pb = find_playbook(pathlib.Path(a.playbooks), rid)
            if pb is None:
                warnings.append(f"{rid}: no playbook found")
            else:
                check_playbook(pb, errors)
    if a.roster:
        check_roster(pathlib.Path(a.roster), roles, errors, warnings)
    states = dry_run(files, pathlib.Path(a.install_dir), a.manifest_name) if a.dry_run else None
    if a.org_chart:
        chart = org_chart(read_roster(pathlib.Path(a.roster)), errors, warnings)
        print("```mermaid\n" + chart + "\n```")
    if a.json:
        print(json.dumps({"roles": len(roles), "errors": errors, "warnings": warnings, "dry_run": states}, indent=2))
    else:
        log = sys.stderr if a.org_chart else sys.stdout
        for e in errors:
            print(f"ERROR {e}", file=log)
        for w in warnings:
            print(f"WARN  {w}", file=log)
        if states is not None:
            for k, v in states.items():
                print(f"{k}: {len(v)}" + (f" ({', '.join(v)})" if v and k not in ("new", "updated", "unchanged") else ""))
        print(f"{len(roles)} roles, {len(errors)} errors, {len(warnings)} warnings", file=log)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
