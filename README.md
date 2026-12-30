<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Talent Operations Agent: Turn agreed role changes into validated agent files. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Talent Operations Agent: AI agent role builder

<h3>Know before install when an agent's file and your roster disagree.</h3>

Works in Claude Code, ChatGPT, Gemini, Codex, Cursor and GitHub Copilot.

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.3.0" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/talent-operations-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of validate_roles.py: a role file whose model differs from the roster is flagged, then the checked set is clean." width="100%"></picture></p>

</div>

**Talent Operations Agent** is a free, open-source AI agent skill. It turns agreed role changes into validated agent files and playbooks, keeps the roster in step and hands a person one clear install step. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>It will not overwrite a hand edit</h3>

<img align="right" src="assets/row-1.svg" alt="It will not overwrite a hand edit: quoted from the worked example" width="470">

A dry run compares each file with the install folder and says which edits made by hand would be lost.

<br clear="all">

<h3>The roster wins a disagreement</h3>

<img align="right" src="assets/row-2.svg" alt="The roster wins a disagreement: quoted from the worked example" width="470">

When the file and the roster differ, the file is changed back in the same change, so the two never drift apart.

<br clear="all">

<h3>Fewest tools first</h3>

<img align="right" src="assets/row-3.svg" alt="Fewest tools first: quoted from the worked example" width="470">

A new agent gets only the tools its job needs, so a writer has no shell and no web.

<br clear="all">

**What it won't do:** deciding which roles exist (use the [Head of People Agent](https://github.com/bhaweshtibrewal/head-of-people-agent)), reviewing how an agent performs (use the [AI Performance Coach Agent](https://github.com/bhaweshtibrewal/ai-performance-coach-agent)) or routing work (use the [Agent Fleet Dispatcher Agent](https://github.com/bhaweshtibrewal/agent-fleet-dispatcher-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

The skill turns your agent into the roster and role-file maintainer for an AI agent team. It:

1. Writes a new agent role file and playbook from an agreed charter, with the fewest tools the role needs.
2. Applies the smallest correct edit to an existing role.
3. Keeps the roster in step with the role files and clears settings drift.
4. Validates every change with a shipped validator (`scripts/validate_roles.py`, standard library only): frontmatter, required sections, a "Done when" per playbook section, roster rows and drift.
5. Runs a dry run against your install folder that sorts each file into new, updated, unchanged, refused, hand-edited or orphaned. It never writes there.
6. Writes one clear install item for a person to run, with examples for a Claude Code agents folder and an `AGENTS.md` file.
7. Prepares the clean retirement of a role.
8. **Self-setup.** On first use it reads `.crew/profile.md` and `.crew/talent-operations-agent.md`, detects what it can and asks at most 5 questions with defaults (never a secret, never over your edits).

It never decides that a role exists. A head of people agent proposes and a named human approves.

The references folder holds an agent file template, a playbook template, an install handoff guide, an invented example
team that passes the validator and a worked example. Run the tests with `python3 -I tests/run_all.py`.

It also draws the org chart. `--org-chart` turns the roster into a Mermaid flowchart of reporting lines, grouped by
team, flags managers missing from the roster and fails on a reporting loop. Re-run it whenever a role changes.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/talent-operations-agent
cd talent-operations-agent/examples
python3 ../skills/talent-operations-agent/scripts/validate_roles.py --roles roles-drift/ --roster roster.csv
python3 ../skills/talent-operations-agent/scripts/validate_roles.py --roles roles/ --roster roster.csv
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/talent-operations-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add talent-operations -- npx -y bhaweshtibrewal-crew --only talent-operations-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

Install it and ask for a task. The first time, it looks for `.crew/profile.md` (facts every crew member shares) and
`.crew/talent-operations-agent.md` (this role's answers). If they are missing it detects what it can from your project, asks at most
5 short questions with a default for each and shows what it will save before saving it. Say "skip" to use the
defaults and get the task done now, or "reconfigure" later to change the answers. It never stores a secret (only the
name of an environment variable) and never overwrites a line you edited.

## How it works

1. The skill is one folder: `skills/talent-operations-agent/SKILL.md` plus 4 reference files and one script that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Work in short, plain sentences.
- Start writing only once a brief has been signed off. When it is vague, ask first.
- Validate after every change, however small.
- Never run the install step yourself. Never write into the folders agents are installed to.
- Keep every guardrail intact. Loosening a role's limits or dropping a human approval needs both the head of
  people agent and the decision maker to agree.
- Keep credentials, private contact info plus material from other projects out of every role file.
- Never invent facts, numbers or quotes.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Write the files for the new onboarding agent from this agreed charter."
- "Draw our agent org chart from the roster and tell me if any reporting line is broken."
- "Apply this agreed fix to the QA agent's playbook."
- "The roster says one model but the file says another. Sort it out."
- "Prepare the install step for today's role changes."
- "Retire the old summary agent now that it is approved."

## Example prompts

```text
Here is the agreed charter for a release notes agent. Write its agent file, playbook and roster row.
Apply this agreed edit to the support agent: it must escalate refund requests instead of answering them.
Prepare the install item for the three role changes we approved today.
Validate team/agents against team/roster.csv and dry-run the install into .claude/agents.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Talent Operations Agent is one folder in the open Agent Skills format (`skills/talent-operations-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install talent-operations-agent@bhaweshtibrewal` or copy `skills/talent-operations-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/talent-operations-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/talent-operations-agent
mkdir -p ~/.agents/skills && cp -R talent-operations-agent/skills/talent-operations-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Talent Operations Agent?

Talent Operations Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It turns agreed role changes into validated agent files and playbooks, keeps the roster in step and hands a person one clear install step.

### Is Talent Operations Agent a Claude skill?

Yes. Talent Operations Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Talent Operations Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Talent Operations Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/talent-operations-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Talent Operations Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Talent Operations Agent installed?

Run `npx skills add bhaweshtibrewal/talent-operations-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

### Is Talent Operations Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install talent-operations-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/talent-operations-agent
/plugin install talent-operations-agent@talent-operations-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/talent-operations-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/talent-operations-agent
cp -R talent-operations-agent/skills/talent-operations-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/talent-operations-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/talent-operations-agent/SKILL.md          the workflow (Agent Skills format)
skills/talent-operations-agent/references/playbooks, templates, checklists and an example team
skills/talent-operations-agent/scripts/validate_roles.py  the validator and dry run
tests/                            offline tests: python3 -I tests/run_all.py
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, tests, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/talent-operations-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Talent Operations Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
