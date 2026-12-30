# Worked example: six files, three that work

Invented agents and runs. A founder copied agent files from the web over some months. They are in `examples/solo/` in
the repo.

`python3 -I scripts/agent_audit.py --agents agents --transcripts transcripts --today 2026-03-31 --ignore-age` prints:

```text
5 agents, about 169 tokens of descriptions in every session (4 characters a token, an estimate)
KEEP      code-reviewer: ran 11 times, about 29 tokens a session
KEEP      support-reply: ran 6 times, about 22 tokens a session
KEEP      release-notes: ran 4 times, about 19 tokens a session
PARK      seo-writer: ran 0 times, about 73 tokens a session
MERGE     bug-hunter: ran 0 times, asks for the same work as code-reviewer, about 26 tokens a session
IDLE TOOL release-notes: never used Grep, WebFetch in 4 runs. Take them out
ALL TOOLS seo-writer: no tools line, so it may use every tool you have.
ALL TOOLS support-reply: no tools line, so it may use every tool you have. It used only: Grep, Read
SAME ASK  bug-hunter and code-reviewer: 70% of the words match (bug, code, commit, missing, problem, security). Which one should Claude pick?
FIX       old-tester.md: no description, so Claude Code skips it
3 ran, 2 did not. Parking those saves about 99 tokens in every session
```

## What she did with it, in ten minutes

| Finding | Change |
|---|---|
| bug-hunter and code-reviewer want the same work and only one ever ran | the one good line of bug-hunter, "when a test fails", went into code-reviewer. The file is parked |
| seo-writer never ran | parked |
| support-reply may use every tool and used two | `tools: Read, Grep`. An agent that reads customer mail has no shell now |
| release-notes never used two of its four | `tools: Read, Write` |
| old-tester has no description, so it never loaded at all | deleted by her, nobody had missed it |

The tokens were the small part: 99 in a session. What counted was the rights. A pasted customer mail can carry an
instruction, and the agent that read it could have run commands.

## The code-reviewer line after the merge

```yaml
description: Reviews a change for bugs, security problems and missing tests. Use before a commit, after changing code or when a test fails. Not for style or naming.
```

She ran the audit again after 30 days.
