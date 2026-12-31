## Instruction File

Puts the `## Project Workflows Configuration` block where every agent tool reads it. The files named here are in the project root. Change nothing but the block, the import line and the table in `PROJECT.md` (below), delete no file, and never create `AGENTS.md`.

The block runs from its heading to the next `#` or `##` heading, or to the end of the file. An `@` import line is never part of it.

**One file, two names:** symlinks can make `AGENTS.md`, `CLAUDE.md` and `.claude/CLAUDE.md` the same file. Test each of the three pairs with `test <a> -ef <b>`. Names that are the same file count as one, under the first of them in that order: a block in it is there once, so never move or remove it between those names. If `CLAUDE.md` or `.claude/CLAUDE.md` is the same file as `AGENTS.md`, add no import line.

### 1. Write the block

The target is the first match:

| Project has | Target |
|-------------|--------|
| `AGENTS.md` | `AGENTS.md` |
| The block already in `CLAUDE.md` or `.claude/CLAUDE.md` | that file (`CLAUDE.md` if both) |
| `CLAUDE.md` | `CLAUDE.md` |
| `.claude/CLAUDE.md` | `.claude/CLAUDE.md` |
| None of these | `CLAUDE.md`, created |

Then look for the block in `AGENTS.md`, `CLAUDE.md` and `.claude/CLAUDE.md`:

- **In none:** append the contents of `./references/claude-md-block.md` to the target, after a blank line, verbatim except that `<CONFIG_DIR>` becomes the folder (Step 1). The table goes with it (**The table**, below).
- **Only in the target:** write nothing, apart from the folder line below.
- **Only in another file:** show the lines that would move, then ask:
  > "The plugin's instructions are in `{file}`. OpenCode reads `AGENTS.md`, so it doesn't see them there. Move them to `AGENTS.md`?"

  If yes, append those lines to `AGENTS.md` unchanged, after a blank line, then remove them from `{file}`. If no, leave them and add none to `AGENTS.md`. If both `CLAUDE.md` and `.claude/CLAUDE.md` have the block, move only the one in `CLAUDE.md`; then treat the other as in the next bullet.
- **In the target and in another file:** show the other copy, then ask:
  > "The plugin's instructions are in both `{target}` and `{file}`. Remove the copy in `{file}`?"

**The table.** The guide relies on the table at the top of `PROJECT.md`. When `PROJECT.md` has none, the guide and the table are one change: the table of `../templates/PROJECT.md`, above `## Overview`, with a row for each of its files that exists, for each file that a section links to (`./section-templates.md § Where Sections Go`) and for a `PRD-MANIFEST.md` that `pw-testing-spec` still reads because `SPEC-MANIFEST.md` is absent or not configured ("Read when" as for `SPEC-MANIFEST.md`). Show both and ask before writing; if the user declines, change neither.

**The folder line.** A block that was already there can name another folder. In each file that has the block, when its "Config directory" line does not name `<CONFIG_DIR>`, show the line and the new one, then ask:
> "The guide in `{file}` names `{old folder}`, but this project's configuration is in `<CONFIG_DIR>/`. Change the line? If the file is committed, your teammates get the change too."

If no, leave the line and tell the user that the skills find `<CONFIG_DIR>/`, but whoever follows the guide may look in the wrong folder.

### 2. Make Claude Code load it

Only when the block is in `AGENTS.md` and no longer in another of these files (Claude Code loads a copy there by itself). Claude Code skips that file when the project folder or a folder above it has one of the files this lists (run it in the project root), unless one of them imports it:

```bash
d=$(pwd); while :; do ls "$d/CLAUDE.md" "$d/.claude/CLAUDE.md" "$d/CLAUDE.local.md" 2>/dev/null; [ "$d" = / ] && break; d=$(dirname "$d"); done
```

Leave `~/.claude/CLAUDE.md` out of the list: it does not count. An import is `@<path>`, outside code spans and fenced blocks, where the path (relative to the file that holds it) leads to the project's `AGENTS.md`.

If the list is empty or a listed file already imports it, do nothing. Otherwise pick the line:

| Project has | Line | Goes in |
|-------------|------|---------|
| `CLAUDE.md` | `@AGENTS.md` | `CLAUDE.md` |
| Only `.claude/CLAUDE.md` | `@../AGENTS.md` | `.claude/CLAUDE.md` |
| Neither | `@AGENTS.md` | a new `CLAUDE.md` holding only that line |

Then ask, using the first question if the file exists and the second if not:

> "Claude Code skips `AGENTS.md` here because of `{listed file}`, so it won't load the plugin's instructions. Add the line `{line}` to `{file}`?"

> "Claude Code skips `AGENTS.md` here because of `{listed file}`, so it won't load the plugin's instructions. Create a `CLAUDE.md` holding only the line `@AGENTS.md`?"

If yes, put the line on its own line at the end of the file, after a blank line. If no, tell the user that Claude Code will not load the instructions without it.

### 3. Tell the user

Say which file has the block. If `AGENTS.md` does not have it, also say:

- when it is in `.claude/CLAUDE.md`: OpenCode does not read that file and needs an `AGENTS.md` to see the instructions.
- when it is in `CLAUDE.md` and the project has an `AGENTS.md`: OpenCode does not see the instructions.
