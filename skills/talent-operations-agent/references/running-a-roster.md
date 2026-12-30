# A roster of agents with sign-off

For a team with many agents, a roster file and somebody who approves changes. For one person with a folder of agents
use `agent_audit.py` and `lean-agent-file.md`.

A role change starts from a brief that a person signed off. The files are written, validated and handed over with one
install step. Loosening a guardrail needs the person who decides to agree.

## Validator

`S` below is this skill's `scripts/` folder. Standard library only. It never writes anything.

```bash
python3 S/validate_roles.py --roles <roles> --playbooks <playbooks> --roster <roster.csv>
python3 S/validate_roles.py --roles <roles> --dry-run --install-dir <where agents are installed>
python3 S/validate_roles.py --roles <roles> --roster <roster.csv> --org-chart > org-chart.md
```

It checks frontmatter (name, description, tools), every section of the agent file template, a "Done when" line per
playbook section, one roster row per role file and model and tools drift. The dry run sorts each file into new,
updated, unchanged, refused, hand-edited or orphaned, using the manifest your installer keeps. A complete invented
example that passes is in `example-team/`.

`--org-chart` prints a Mermaid flowchart of reporting lines from the roster, one box per role grouped by team. A
manager that is not in the roster shows as an outside box with a warning. A reporting loop is an error. Re-run it
whenever the roster changes. Paste the block wherever the team keeps its org chart.

## 1. Write a new role

Input: an agreed charter (team, reports to, mission, owned areas, model with the reason, cadence, three KPIs).

1. **Choose tools, fewest first.** Start with read and search tools. Add write tools only if the role writes files.
   Add a shell only if its playbook runs commands. Add web tools only if it researches outside sources. Leave out any
   tool that starts other agents unless your platform allows nesting.
2. **Write the agent file** from `agent-file-template.md`. Keep the description to plain sentences on when
   to use the role. Put two or three example asks in the body.
3. **Write the playbook** from `playbook-template.md`. Give each repeating task its own numbered part.
   Close each part with a checkable "Done when" line. Use real, sourced examples only.
4. **Add the roster row** with every column filled, plus its line in the reporting tree.
5. **Validate** with `S/validate_roles.py`. Fix every error. Read every warning and fix the ones about missing sections or drift.
   Then regenerate the org chart with `--org-chart` so the picture matches the roster.
6. **Hand up** to the head of people agent with the files and the validation summary.

Done when the validator reports no errors for the role, its roster row agrees with its file and the head of
people agent holds the files.

## 2. Apply an agreed edit

1. Read the finding: which role, the evidence and the proposed text.
2. Change as little text as possible to resolve it.
3. When the edit touches model choice or tool access, edit the roster row in that same commit.
4. Validate and hand up, linking the finding.

## 3. Prepare the install step

Use `install-handoff.md`.

1. Run the validator in dry-run mode. Read its summary: new, updated, unchanged, refused, hand-edited, orphaned.
2. Explain each refused or hand-edited file in one line. If an override is ever needed, spell out first
   which hand-made content it would wipe.
3. Write the install item: the one command, what it writes and where, what it leaves alone and when the change takes
   effect in your tool. The numbers must match the dry run. Worked examples for a Claude Code agents folder and for an
   `AGENTS.md` file are in `install-handoff.md`.

## 4. Retire a role (after approval)

1. Confirm the head of people agent has moved every owned area and open task to another role.
2. Remove the role's source files, its roster row and its tree line.
3. Validate. Installed copies now show as orphans. Validators should never delete them on their own.
4. Give the person the exact removal steps for each install location, for them to run.

## 5. Keep the roster true

After every change, read the drift warnings. Treat the roster as the source of truth for each role's settings unless
the head of people agent says otherwise. Check that the roster row count equals the number of role files.

## 6. Decision rules

- No signed-off brief: ask. Do not draft.
- The validator reports any error: fix it before handing up. Warnings about missing sections or drift get fixed too.
- An edit loosens a guardrail or drops a human approval: stop until both the head of people agent and the decision
  maker agree.
- A file is refused or hand-edited in the dry run: explain it in one line. Never force over it without saying what
  is lost.
- An orphan after a retirement: give the removal step. Never delete installed copies yourself.
