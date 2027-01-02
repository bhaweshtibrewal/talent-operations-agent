# Changelog

All notable changes to Talent operations are listed here. Versions follow semantic versioning.

## v0.6.4

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.3

- The page has a new title: "Talent Operations: see which AI agents earn their place". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.6.2

- Fixed: `agent_audit.py --repeats` grouped titles by their first word. On a real history that gave a long list of words such as "round", "finish" and "independent". It groups by what is done to what now, such as "review pull request". It shows the first three with runs, tokens, tools and one title.
- New: `--repeats --draft new-agent.md` writes the first job as an agent file with the tools at least half of its runs used. What the runs cannot tell stands in square brackets. It never writes over a file.
- Changed: `--repeats` prints one short title for each job. Before, it printed single words only. Read the output before you share it.

## v0.6.1

- Fixed: `agent_audit.py` printed names from an agent file with their terminal codes and hidden characters, for example out of a repo you cloned. They are taken out now, from the names of files too.

## v0.6.0

- New: `agent_audit.py --fix` writes one diff with a tools line made from the tools each agent used in three runs or more, and prints the exact lines to park the rest. It changes no agent file and never writes over a file.
- New: a RISK line for an agent that reads mail or web pages and may also run commands, write or send.
- New: `agent_audit.py --repeats` needs no agent file. It shows the jobs you hand to a general agent again and again, with the tools they used.
- Removed: the roster half (validator, sign-off, org chart, long templates and the example team). It served a big organisation and contradicted the short agent file. It stays in v0.5.0. If you use `validate_roles.py`, stay on that version. Know that it says "0 roles, 0 errors" for a folder with no role files.

## v0.5.0

- New: `agent_audit.py` checks any folder of Claude Code agents against what really ran: the cost of each description, runs, tools never used, files that never load, two agents for one job and a keep, park or merge pick. It needs no roster and prints no word of a transcript.
- New: `references/lean-agent-file.md`, with a test if it should be an agent at all, a short file ready to copy and three asks to try it.
- The path for one person comes first. The roster, the sign-off and the validator moved word for word into `references/running-a-roster.md`. `SKILL.md` is shorter and gives a result before it asks anything.
- The worked example is one founder's folder. The roster example is kept as `worked-example-roster.md`.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `talent-operations-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
- Upgraded after the crew review: new workflow steps, references, a worked example and named hand-offs.
