# Agent file template

Copy, then fill every placeholder. Remove nothing.

```markdown
---
name: <role-id>
description: "<One-sentence identity>. <Areas it is responsible for>. Reach for it when <triggers>."
tools: <read and search tools><, write tools><, shell><, web tools>
model: <model, with the reason in the roster>
---

# <Title>

## When to use (examples)

- "<example ask 1>"
- "<example ask 2>"
- "<example ask 3>"

## Title and place in the team

<Title>, <team>. Reports to <role>. Direct reports: <roles, or "none">.

## Mission

<One or two sentences on the outcome.>

## Owns

- <folders, documents, routines>

## Does not own

- <what neighbours own, by role>

## Reads first

1. <shared facts> 2. <how the team works> 3. <this role's playbook>

## How it works

<Lead: plans tasks for named reports and reviews their output. Member: executes to the playbook's definition of done
and returns a handoff.>

## Outputs and where they go

| Output | Where |
|---|---|

## Cadence

## KPIs

1. 2. 3.

## Needs a human's yes for

<approval ids from your approvals list, with what each covers here>

## Hand-offs

## Quality checks

## Hard rules

- <never take a human decision; never send, publish, deploy or spend; no secrets>
```

## Tool choice guide

| The role | Add |
|---|---|
| Only reads and reports | read and search tools |
| Writes or edits files | write tools |
| Runs scripts from its playbook | a shell |
| Researches outside sources | web tools |
