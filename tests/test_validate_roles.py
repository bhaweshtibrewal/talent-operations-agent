import json
import os
import pathlib
import shutil
import sys
import tempfile
import contextlib
import io

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "talent-operations-agent" / "scripts"))
import validate_roles as V  # noqa: E402

EXAMPLE = ROOT / "skills" / "talent-operations-agent" / "references" / "example-team"


def run(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = V.main(args)
    return code, buf.getvalue()


def copy_example(tmp):
    dst = pathlib.Path(tmp) / "team"
    shutil.copytree(EXAMPLE, dst)
    return dst


def test_shipped_example_passes():
    code, out = run(["--roles", str(EXAMPLE / "roles"), "--playbooks", str(EXAMPLE / "playbooks"),
                     "--roster", str(EXAMPLE / "roster.csv")])
    assert code == 0, out
    assert "0 errors, 0 warnings" in out


def test_missing_section_and_bad_name_are_errors():
    with tempfile.TemporaryDirectory() as tmp:
        team = copy_example(tmp)
        f = team / "roles" / "release-notes-writer.md"
        text = f.read_text().replace("## Hard rules", "## Rules").replace("name: release-notes-writer", "name: other")
        f.write_text(text)
        code, out = run(["--roles", str(team / "roles")])
        assert code == 1
        assert "missing section '## Hard rules'" in out
        assert "does not match the file name" in out


def test_playbook_needs_done_when():
    with tempfile.TemporaryDirectory() as tmp:
        team = copy_example(tmp)
        pb = team / "playbooks" / "release-notes-writer.md"
        pb.write_text(pb.read_text().replace("**Done when:** the draft", "Finished: the draft"))
        code, out = run(["--roles", str(team / "roles"), "--playbooks", str(team / "playbooks")])
        assert code == 1 and "has no 'Done when' line" in out


def test_roster_rows_and_drift_markdown():
    with tempfile.TemporaryDirectory() as tmp:
        team = copy_example(tmp)
        md = team / "roster.md"
        md.write_text("| Role | Model | Tools |\n|---|---|---|\n"
                      "| `release-notes-writer` | a large model | Read, Write |\n| ghost-role | x | Read |\n")
        code, out = run(["--roles", str(team / "roles"), "--roster", str(md)])
        assert code == 1
        assert "row 'ghost-role' has no role file" in out
        assert "drift: release-notes-writer: roster model" in out
        assert "roster tools differ" in out


def test_dry_run_six_states_and_never_writes():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        roles = tmp / "roles"
        roles.mkdir()
        base = (EXAMPLE / "roles" / "release-notes-writer.md").read_text()
        for n in ("a-new", "b-updated", "c-unchanged", "d-refused", "e-handedited"):
            (roles / f"{n}.md").write_text(base.replace("release-notes-writer", n))
        inst = tmp / "installed"
        inst.mkdir()
        old = base.replace("release-notes-writer", "b-updated").replace("Every release", "Most releases")
        (inst / "b-updated.md").write_text(old)
        shutil.copy(roles / "c-unchanged.md", inst / "c-unchanged.md")
        (inst / "d-refused.md").write_text("someone else's file\n")
        installed_e = base.replace("release-notes-writer", "e-handedited").replace("Mission", "Mission") + "old\n"
        (inst / "e-handedited.md").write_text(installed_e + "hand edit\n")
        (inst / "f-orphan.md").write_text("retired\n")
        manifest = {
            "b-updated.md": V.sha(inst / "b-updated.md"),
            "c-unchanged.md": V.sha(inst / "c-unchanged.md"),
            "e-handedited.md": __import__("hashlib").sha256(installed_e.encode()).hexdigest(),
            "f-orphan.md": V.sha(inst / "f-orphan.md"),
        }
        (inst / ".roles-manifest.json").write_text(json.dumps(manifest))
        before = {p.name: (p.read_bytes(), os.stat(p).st_mtime_ns) for p in inst.iterdir()}
        code, out = run(["--roles", str(roles), "--dry-run", "--install-dir", str(inst), "--json"])
        after = {p.name: (p.read_bytes(), os.stat(p).st_mtime_ns) for p in inst.iterdir()}
        assert before == after, "the install folder must never change"
        states = json.loads(out)["dry_run"]
        assert states == {"new": ["a-new.md"], "updated": ["b-updated.md"], "unchanged": ["c-unchanged.md"],
                          "refused": ["d-refused.md"], "hand-edited": ["e-handedited.md"], "orphaned": ["f-orphan.md"]}


def test_bad_input_exit_codes():
    assert run(["--roles", "/no/such/folder"])[0] == 2
    with tempfile.TemporaryDirectory() as tmp:
        assert run(["--roles", tmp, "--dry-run"])[0] == 2


def test_org_chart_draws_lines_and_outside_boss():
    rows = [{"role": "lead", "title": "Docs Lead", "team": "product", "reports to": "head of product"},
            {"role": "writer", "title": "Docs Writer", "team": "product", "reports to": "Docs Lead"}]
    errors, warnings = [], []
    chart = V.org_chart(rows, errors, warnings)
    assert chart.startswith("flowchart TD") and "n_lead --> n_writer" in chart
    assert "(outside roster)" in chart and len(warnings) == 1 and not errors


def test_org_chart_flags_reporting_loop():
    rows = [{"role": "a", "title": "A", "team": "t", "reports to": "b"},
            {"role": "b", "title": "B", "team": "t", "reports to": "a"}]
    errors = []
    V.org_chart(rows, errors, [])
    assert errors and "loop" in errors[0]


def test_org_chart_cli_on_example_team():
    ex = ROOT / "skills" / "talent-operations-agent" / "references" / "example-team"
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = V.main(["--roles", str(ex / "roles"), "--roster", str(ex / "roster.csv"), "--org-chart"])
    text = out.getvalue()
    assert code == 0 and "```mermaid" in text and "Release Notes Writer" in text


def test_org_chart_needs_roster():
    ex = ROOT / "skills" / "talent-operations-agent" / "references" / "example-team"
    with contextlib.redirect_stderr(io.StringIO()):
        assert V.main(["--roles", str(ex / "roles"), "--org-chart"]) == 2



# --- crew profile (.crew/) -------------------------------------------------------------------------------
def _load_fresh(rel, name):
    import importlib.util as _iu
    import pathlib as _pl
    root = _pl.Path(__file__).resolve().parents[1]
    sp = _iu.spec_from_file_location(name + "_profile_test", root / rel)
    mod = _iu.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def _in_temp_dir(fn):
    import os as _os
    import tempfile as _tf
    old = _os.getcwd()
    with _tf.TemporaryDirectory() as tmp:
        _os.chdir(tmp)
        try:
            return fn(tmp)
        finally:
            _os.chdir(old)

REL = "skills/talent-operations-agent/scripts/validate_roles.py"


def test_runs_with_no_crew_folder_and_reads_profile():
    import contextlib, io, os
    mod = _load_fresh(REL, "validate_roles")
    def body(tmp):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            assert mod.main([]) == 2
        assert "roles_dir" in err.getvalue()
        os.makedirs("roles")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert mod.main(["--roles", "roles"]) in (0, 1), "runs with no .crew/ folder"
        os.makedirs(".crew")
        with open(".crew/profile.md", "w") as fh:
            fh.write("roles_dir: roles\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = mod.main([])
        assert code in (0, 1), code
    _in_temp_dir(body)
