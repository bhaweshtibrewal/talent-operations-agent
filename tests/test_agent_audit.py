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


def folder(tmp, header, tools, runs=3, title="Check"):
    """One agent file and `runs` runs of it, each with these tools."""
    agents, logs = pathlib.Path(tmp, "agents"), pathlib.Path(tmp, "logs", "p", "s", "subagents")
    agents.mkdir()
    logs.mkdir(parents=True)
    (agents / "a.md").write_text(header, encoding="utf-8")
    for i in range(runs):
        (logs / f"r{i}.meta.json").write_text(json.dumps({"agentType": "a" if header else "general-purpose", "description": f"{title} {i} billing"}), encoding="utf-8")
        blocks = [{"type": "tool_use", "id": f"x{i}{t}", "name": t, "input": {}} for t in tools]
        (logs / f"r{i}.jsonl").write_text(json.dumps({"timestamp": "2026-03-20T10:00:00Z", "message": {"content": blocks}}) + "\n", encoding="utf-8")
    (logs.parent.parent / "main.jsonl").write_text("\n".join(call("a", "2026-03-20", f"m{i}") for i in range(runs)) + "\n", encoding="utf-8")


def fix(header, tools, runs=3, more=()):
    """(what was said, the agent file after the diff was applied or None, the diff)."""
    import shutil, subprocess
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        folder(tmp, header, tools, runs)
        os.chdir(tmp)
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                assert audit.main(["--agents", "agents", "--transcripts", "logs", "--today", "2026-03-31", "--ignore-age", "--fix", "f.diff", *more]) == 0
            diff = pathlib.Path("f.diff").read_text(encoding="utf-8") if os.path.exists("f.diff") else None
            assert pathlib.Path("agents/a.md").read_text(encoding="utf-8") == header, "the script itself changed an agent"
            if diff and shutil.which("patch"):
                subprocess.run(["patch", "-p0", "-i", "f.diff"], check=True, capture_output=True)
            return out.getvalue(), pathlib.Path("agents/a.md").read_text(encoding="utf-8"), diff
        finally:
            os.chdir(old)


def test_fix_writes_the_tools_line_from_what_ran():
    said, after, diff = fix("---\nname: a\ndescription: Checks invoices.\n---\nbody\n", ["Read", "Grep", "SubagentHandback"])
    assert "+tools: Grep, Read\n" in diff and "patch -p0" in said
    said, after, diff = fix("---\nname: a\ndescription: x\ntools:\n  - Read\n  - Bash(git log *)\n  - WebFetch\nmodel: haiku\n---\nbody\n", ["Read", "Bash"])
    assert "+tools: Read, Bash(git log *)\n" in diff and "+model" not in diff and "RISK      a: reads text from outside (WebFetch)" in said


def test_fix_touches_nothing_it_cannot_prove():
    head = "---\nname: a\ndescription: Checks invoices.\ntools: Read, Grep\n---\nbody\n"
    assert fix(head, ["Read"], runs=2)[2] is None  # two runs prove nothing
    assert fix(head, ["Read", "Grep"])[2] is None
    said, _, diff = fix(head, ["Write"])  # what ran does not fit the file: say it, change nothing
    assert diff is None and "No tools line to change" in said


def test_fix_never_writes_over_a_file():
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp, "f.diff")
        p.write_text("mine", encoding="utf-8")
        code, _, err = run(ONE, [], "--fix", str(p))
        assert code == 2 and "exists" in err and p.read_text(encoding="utf-8") == "mine"


def test_repeats_need_no_agent_file():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert audit.main(["--repeats", "--transcripts", str(ROOT / "examples/solo/transcripts"), "--today", "2026-03-31"]) == 0
    text = out.getvalue()
    assert 'REPEAT 1  reconcile invoices: 3 runs. Example: "' in text and "tools: Read in 3, Bash in 2" in text and "quote" not in text, text
    with tempfile.TemporaryDirectory() as tmp:
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                audit.main(["--repeats", "--transcripts", tmp])
                assert False
            except SystemExit as stop:
                assert stop.code == 2


# Independent review of 2026-12-31.
def test_control_codes_and_hidden_characters_of_an_agent_file_stay_off_the_screen():
    esc, rlo = "\x1b", "\u202e"
    files = {f"a{esc}[2J.md": f"---\nname: bil{esc}[31mling{rlo}\ndescription:\tChecks\tinvoices{esc}]0;x\x07.\n---\nbody\n", f"b{esc}c.md": "no header\n",
             "ok.md": "---\nname: caf\u00e9-\u65e5\u672c\ndescription: Books rooms.\n---\n"}
    code, out, err = run(files, [call("other", "2026-03-30"), call("other", "2026-01-01", "t2")], "--fix", os.path.join(tempfile.mkdtemp(), "x.diff"))
    assert code == 0 and esc not in out + err and rlo not in out and "\x07" not in out, repr(out)
    assert "bil[31mling" in out and "caf\u00e9-\u65e5\u672c" in out and "by hand" in out, out


def repeats(titles, *more, tools=("Read",), tokens=None):
    """What --repeats says to general-purpose runs with these titles."""
    with tempfile.TemporaryDirectory() as tmp:
        sub = pathlib.Path(tmp, "p", "s", "subagents")
        sub.mkdir(parents=True)
        for n, title in enumerate(titles):
            (sub / f"agent-{n}.meta.json").write_text(json.dumps({"agentType": "general-purpose", "description": title}), encoding="utf-8")
            use = {"input_tokens": tokens or 0, "output_tokens": 10 * n, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 999} if tokens else {}
            line = {"timestamp": "2026-03-30T10:00:00Z", "message": {"id": f"m{n}", "usage": use, "content": [{"type": "tool_use", "id": f"t{n}{t}", "name": t, "input": {}} for t in tools]}}
            (sub / f"agent-{n}.jsonl").write_text((json.dumps(line) + "\n") * 2, encoding="utf-8")  # one message is often written twice
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = audit.main(["--repeats", "--transcripts", tmp, "--today", "2026-03-31", *more])
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue(), err.getvalue()


# A blind reader of 2026-12-31: on a real history the groups were loose words such as "round", "finish" and "independent".
MESSY = ["Round 2 review of pull request 12", "Independent review pull request 13", "Finish review: pull request 14", "[task:x] Review pull request 15",
         "Round 3 fix login page", "Fix login page again", "Final fix for the login page", "Round 4 translate menu", "Round 5 count birds", "Finish the walls",
         "Write newsletter May", "Write newsletter June", "Next: write newsletter July", "Test checkout", "Test checkout twice", "Independent test of checkout"]


def test_repeats_are_a_verb_and_its_object_and_only_three():
    code, out, _ = repeats(MESSY, tokens=1000)
    heads = [x.split(":")[0].split("  ")[1] for x in out.splitlines() if x.startswith("REPEAT")]
    assert code == 0 and heads == ["review pull request", "fix login page", "test checkout"], out
    assert "4 runs, half of them over 1,010 tokens" in out and 'Example: "Review pull request 15"' in out, out
    assert "1 more came back three times or more" in out, out


def test_the_first_repeat_becomes_a_draft_and_nothing_is_overwritten():
    with tempfile.TemporaryDirectory() as tmp:
        new = pathlib.Path(tmp, "new.md")
        code, out, _ = repeats(MESSY, "--draft", str(new), tools=("Read", "Grep", "SubagentHandback", "ToolSearch"))
        text = new.read_text(encoding="utf-8")
        assert code == 0 and "name: review-pull-request\n" in text and "tools: Grep, Read\n" in text and "Finished when: [" in text and "Review pull request 15" in text, text
        assert audit.frontmatter(text)["description"].startswith("Use when") and "Not for [" in text
        assert repeats(MESSY, "--draft", str(new))[0] == 2 and new.read_text(encoding="utf-8") == text
        risky = pathlib.Path(tmp, "risky.md")
        assert "RISK" in repeats(MESSY, "--draft", str(risky), tools=("WebFetch", "Bash"))[1]
        none = pathlib.Path(tmp, "none.md")
        assert "no draft" in repeats(["Fix a", "Write b"], "--draft", str(none))[1] and not none.exists()
    assert audit.main is not None and repeats(MESSY)[0] == 0


def test_draft_without_repeats_stops():
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            audit.main(["--draft", "x.md"])
            assert False
        except SystemExit as stop:
            assert stop.code == 2 and "--repeats" in err.getvalue()
