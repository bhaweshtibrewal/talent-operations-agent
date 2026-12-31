<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Talent Operations Agent: See which of your AI agents really run and what the others may touch. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Talent Operations: see which AI agents earn their place

AI agent role builder: an AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>See which of your AI agents really run and what the others may touch.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.6.3" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/talent-operations-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of agent_audit.py: three agents that ran, two that never did, one that reads outside text and may write and two that may use every tool." width="100%"></picture></p>

</div>

**Talent Operations Agent** is a free, open-source AI agent skill. It checks a folder of Claude Code agents against what really ran, names the ones to keep, park or merge and writes one diff that cuts the tools they never use. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Only the tools a job used</h3>

<img align="right" src="assets/row-1.svg" alt="Only the tools a job used: quoted from the worked example" width="470">

It reads what each agent really used and writes the shorter tools line for you to accept.

<br clear="all">

<h3>The job that deserves its own agent</h3>

<img align="right" src="assets/row-2.svg" alt="The job that deserves its own agent: a captured run" width="470">

It counts the jobs you hand to a general agent again and again.

<br clear="all">

<h3>Two agents that want the same work</h3>

<img align="right" src="assets/row-3.svg" alt="Two agents that want the same work: quoted from the worked example" width="470">

It says which one ran. You keep the good line of the other one and park the file.

<br clear="all">

**What it won't do:** deciding which roles a company needs (use the [Head of People Agent](https://github.com/bhaweshtibrewal/head-of-people-agent)), reviewing how well an agent performs (use the [AI Performance Coach Agent](https://github.com/bhaweshtibrewal/ai-performance-coach-agent)) or routing work (use the [Agent Fleet Dispatcher Agent](https://github.com/bhaweshtibrewal/agent-fleet-dispatcher-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

<h3>Point it at any agents folder and get the fix</h3>

A chat can read your agent files. It cannot tell you that one never ran or that another has a shell it never used. A small
script counts the runs in the transcripts on your own machine and writes one diff. From the invented folder in
`examples/solo/`, shortened:

```text
$ python3 -I agent_audit.py --agents agents --transcripts transcripts --fix agents.diff
KEEP      code-reviewer: ran 11 times, about 29 tokens a session
PARK      seo-writer: ran 0 times, about 73 tokens a session
RISK      release-notes: reads text from outside (WebFetch) and may act on it (Write). [...]
ALL TOOLS support-reply: no tools line, so it may use every tool you have. It used only: Grep, Read

Wrote agents.diff: 2 file(s). Read it first, then from this folder: patch -p0 < agents.diff
```

It prints names and counts, never a word of a chat. It changes no agent file by itself. It does not see how good the work
of an agent is, runs on another machine or a tool you need once a year.

<h3>No agents yet? See the job that deserves one</h3>

`--repeats` shows the three jobs you hand to a general agent most, such as "review pull request": how often, how many tokens, which
tools and one title each. `--draft new-agent.md` writes the first one as an agent file with only the tools those runs used. What the
runs cannot tell (the steps, when it is finished) stands in square brackets for you and your agent to fill. English titles only.

1. **The audit.** Runs, description cost, unused tools, files that never load, overlaps and a pick for each agent.
2. **The diff.** A tools line made from the tools an agent used in three runs or more, and the exact lines to park the rest.
3. **Risk.** Agents that read mail or web pages and may also run commands, write or send.
4. **A new agent.** Agent, skill, hook or saved prompt, then a short file ready to copy.
5. **Wrong picks.** The description fixed and tried with three asks.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/talent-operations-agent
cd talent-operations-agent
python3 -I skills/talent-operations-agent/scripts/agent_audit.py --agents examples/solo/agents --transcripts examples/solo/transcripts --today 2026-03-31 --ignore-age | grep -v SAME
python3 -I skills/talent-operations-agent/scripts/agent_audit.py --repeats --transcripts examples/solo/transcripts --today 2026-03-31 | head -4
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
`.crew/talent-operations-agent.md` (this role's answers). If they are missing it uses its
defaults, does the task and then offers to save your answers, showing every line first. Say "reconfigure" later to
change them. It never stores a secret (only the
name of an environment variable) and never overwrites a line you edited.

## How it works

1. The skill is one folder: `skills/talent-operations-agent/SKILL.md` plus 2 reference files and one script that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown plus `scripts/agent_audit.py`, Python with the standard library only. It uses no network, no background
   process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- One diff, then a yes. Never park, install, delete or overwrite an agent file on your own.
- Park, never delete. A parked file comes back with one line.
- The fewest tools that do the job. An agent that reads mail, web pages or tickets gets no shell and no send tool.
- Never call an agent unused when the history is shorter than the question. Say how far back it goes.
- Loosening a limit or dropping a human approval needs its own clear yes.
- No secrets, private contact details or text from other projects in an agent file.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Which of my agents do I really use?"
- "Claude keeps picking the wrong agent."
- "Write an agent file for release notes."
- "This agent can do too much. Cut its tools."
- "Retire the old summary agent."
- "I keep asking for the same thing. Should it be an agent?"
- "Prepare the install step for today's role changes."

## Example prompts

```text
Which of my agents do I really use and which have too many rights?
Write a short agent file for release notes, with the fewest tools that do the job.
Apply this agreed edit to the support agent: it must escalate refund requests instead of answering them.
Prepare the install item for the three role changes we approved today.
Which of my agents may read mail or web pages and also run commands? Write the diff that stops it.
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

Talent Operations Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It checks a folder of Claude Code agents against what really ran: keep, park or merge, tools never used and files that never load. It also writes short agent files.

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
examples/                         invented input files for the runs on this page
skills/talent-operations-agent/references/       the short agent file and a worked example
skills/talent-operations-agent/scripts/agent_audit.py   the audit, the diff and the repeated jobs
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

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/talent-operations-agent/issues/new?template=agent-got-it-wrong.yml&agent=Talent%20Operations%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/talent-operations-agent/edit/main/skills/talent-operations-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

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
