"""Tests for agent_audit.py: the picks and the hard inputs. Standard library only."""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("agent_audit", ROOT / "skills/talent-operations-agent/scripts/agent_audit.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


def run(files, lines=None, *extra):
    with tempfile.TemporaryDirectory() as tmp:
        agents, logs = pathlib.Path(tmp, "agents"), pathlib.Path(tmp, "logs", "p")
        agents.mkdir()
        logs.mkdir(parents=True)
        for name, text in files.items():
            (agents / name).write_text(text, encoding="utf-8")
        if lines is not None:
            (logs / "s.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = audit.main(["--agents", str(agents), "--transcripts", os.path.join(tmp, "logs"), "--today", "2026-03-31",
                                   "--ignore-age", *extra])
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue(), err.getvalue()


def call(agent, day, ident="t1"):
    return json.dumps({"timestamp": f"{day}T10:00:00Z", "message": {"content": [
        {"type": "tool_use", "id": ident, "name": "Agent", "input": {"subagent_type": agent, "prompt": "private words"}}]}})


ONE = {"a.md": "---\nname: a\ndescription: Checks invoices.\ntools: Read\n---\nbody\n"}


def test_example_folder():
    out = io.StringIO()
    solo = ROOT / "examples/solo"
    with contextlib.redirect_stdout(out):
        assert audit.main(["--agents", str(solo / "agents"), "--transcripts", str(solo / "transcripts"), "--today", "2026-03-31", "--ignore-age"]) == 0
    text = out.getvalue()
    for part in ("KEEP      code-reviewer: ran 11 times", "PARK      seo-writer", "MERGE     bug-hunter", "FIX       old-tester.md",
                 "never used Grep, WebFetch in 4 runs", "It used only: Grep, Read"):
        assert part in text, part


def test_empty_folder_and_missing_folder():
    code, _, err = run({})
    assert code == 2 and "no .md files" in err
    try:
        with contextlib.redirect_stderr(io.StringIO()) as err2:
            audit.main(["--agents", "no-such-folder"])
        assert False
    except SystemExit as stop:
        assert stop.code == 2 and "no folder at" in err2.getvalue()


def test_one_agent_without_history_is_never_called_unused():
    code, out, _ = run(ONE)
    assert code == 0 and "NO RUNS" in out and "UNKNOWN   a" in out and "PARK" not in out


def test_dates_outside_the_window_and_short_history():
    assert "PARK      a: ran 0 times" in run(ONE, [call("a", "2026-01-02")])[1]
    out = run(ONE, [call("a", "2026-03-20"), call("a", "2026-03-20")])[1]
    assert "ran once" in out and "SHORT     the transcripts start on 2026-03-20" in out


def test_header_styles_commas_and_quotes():
    folded = '---\nname: "b"\ndescription: >-\n  Reads "quotes", commas,\n  and 1,234.50 amounts.\ntools:\n  - Read\n  - Bash(git log:*)\n---\n'
    head = audit.frontmatter(folded)
    assert head["name"] == "b"
    assert head["description"].endswith("1,234.50 amounts.") and '"quotes"' in head["description"]
    assert audit.tool_names(head["tools"]) == ["Bash", "Read"] and audit.tool_names("[Read, mcp__x__y]") == ["Read", "mcp__x__y"]


def test_missing_fields_are_named():
    out = run({"x.md": "no header\n", "y.md": "---\ndescription: d\n---\n", "z.md": "---\nname: z\n---\n", **ONE}, [call("a", "2026-02-01")])[1]
    assert out.count("FIX  ") == 3 and "1 agents" in out


def test_broken_lines_are_counted_and_nothing_private_is_printed():
    out = run(ONE, [call("a", "2026-03-20"), '{"timestamp":"2026-03-21", "tool_use" broken'])[1]
    assert "NOT READ  1" in out and "private words" not in out


def test_same_name_twice():
    assert "TWO FILES a: 2 files" in run({**ONE, "b.md": ONE["a.md"]}, [call("a", "2026-03-20")])[1]
