# Install handoff

The person who installs must know exactly what will happen before they run anything. Run the validator's dry run
first:

```bash
python3 scripts/validate_roles.py --roles <roles> --dry-run --install-dir <install folder>
```

The installer should keep a manifest in the install folder (default `.roles-manifest.json`, a map of file name to
sha256 of what it wrote). That is how the dry run tells "updated" from "hand-edited" and "refused".

## Read the dry run

| State | Meaning | What to say |
|---|---|---|
| New | Will be written for the first time | Count only |
| Updated | Will replace an older copy | Count only |
| Unchanged | Nothing to do | Count only |
| Refused | A file is there that the installer did not write | One line: what it is and what forcing would lose |
| Hand-edited | An installed copy was changed by hand | One line: what would be overwritten |
| Orphan | Installed copy with no source (a retired role) | The exact removal step |

## Install item

```text
Install today's role changes (about 2 minutes).
Run, from the team folder:
  <the one install command>
It writes <n> new and <m> updated files into <install locations>. It changes nothing else there.
Refused or hand-edited: <none, or one line each>.
The changes take effect <when your tool loads agent files, for example at the next new session>.
```

## Checks before you hand it over

- [ ] The numbers match the dry run exactly.
- [ ] Every refused or hand-edited file is explained.
- [ ] Removal steps for orphans name the exact paths, one per line.


## Two installer examples

"The one install command" is whatever your team uses. Two common shapes:

### A. Copy into a Claude Code agents folder

For one project the folder is `<project>/.claude/agents/`. A user-level folder also exists; check your tool's docs.

```bash
dest=<project>/.claude/agents
python3 scripts/validate_roles.py --roles team/agents --dry-run --install-dir "$dest"
# only new and updated files, after a person read the dry run:
cp team/agents/release-notes-writer.md "$dest/"
python3 -c 'import hashlib,json,pathlib,sys; d=pathlib.Path(sys.argv[1]); m=d/".roles-manifest.json"; j=json.loads(m.read_text()) if m.exists() else {}; [j.__setitem__(p.name, hashlib.sha256(p.read_bytes()).hexdigest()) for p in map(pathlib.Path, sys.argv[2:])]; m.write_text(json.dumps(j, indent=2))' "$dest" "$dest/release-notes-writer.md"
```

The last line records what was installed so the next dry run can spot hand edits.

### B. Append to an AGENTS.md file

For tools that read one `AGENTS.md` instead of a folder of agent files:

1. Keep each role between two plain marker lines: `BEGIN ROLE release-notes-writer` and
   `END ROLE release-notes-writer`. Plain lines survive tools that strip or refuse HTML comments.
2. To install, replace the text between the markers with the role file's body (everything after the frontmatter).
   Add the block at the end if the markers are missing.
3. To retire, remove the block with its markers.
4. Show the person the diff of `AGENTS.md` before they save it.
