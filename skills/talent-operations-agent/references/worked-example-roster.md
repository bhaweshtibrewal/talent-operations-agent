# Worked example (invented)

Company A runs a small team of AI agents in one repo: `team/agents/`, `team/playbooks/` and `team/roster.csv`.

## 1. The brief

The head of people agent and the founder signed off a charter: a Release Notes Writer, product team, reports to the
product marketing lead, owns the changelog, a mid-size model because the work is short and well defined, cadence on
every release, three KPIs.

## 2. The files

- Tools, fewest first: it reads pull requests and writes one file, so Read, Grep, Glob and Write. No shell, no web.
- Agent file and playbook written from the templates. The shipped copies are in `example-team/`.
- Roster row added with every column filled.

## 3. Validate

```text
$ python3 S/validate_roles.py --roles team/agents --playbooks team/playbooks --roster team/roster.csv
WARN  drift: support-triage: roster model 'a small model' but file model 'a mid-size model'
9 roles, 0 errors, 1 warnings
```

The drift was an older edit. The roster is the source of truth, so the file was changed back to the small model in
the same change.

## 4. Dry run

```text
$ python3 S/validate_roles.py --roles team/agents --dry-run --install-dir .claude/agents
new: 1
updated: 1
unchanged: 6
refused: 0
hand-edited: 1 (qa-checker.md)
orphaned: 0
9 roles, 0 errors, 0 warnings
```

qa-checker.md had been edited by hand in the install folder. One line for the person: "Installing would overwrite a
hand edit that adds a rule about flaky tests. Copy that rule into the source file first."

## 5. Install item

```text
Install today's role changes (about 2 minutes).
Run, from the repo root:
  ./team/install.sh
It writes 1 new and 1 updated file into .claude/agents/. It changes nothing else there.
Hand-edited: qa-checker.md, skipped until its hand edit is copied to the source.
The changes take effect at the next new session in this tool.
```
