## Split PROJECT.md into Files

Turns an existing `PROJECT.md` into the layout of a new setup: a short manifest with files beside it. Commit nothing.

If a version stamp is still older than the current one (the migration was declined), say that the split needs the migration first, change nothing and stop.

Read `./section-templates.md § Where Sections Go`, `shared/worktree-setup.md`, `PROJECT.md` and, if there is one, `SPEC-MANIFEST.md`.

### 1. Work out the result

Change no file yet. When none of these four would change anything, say that there is nothing to do and stop.

1. **Move** the text of each section that has a file in `§ Where Sections Go`, and leave the link, as that section says. Skip a section or subsection that is already linked (`shared/config-location.md`, **Linked files**), also one with notes below the link. Judge `## Tech Stacks Per Repo` one repository at a time: an already linked repository becomes an entry in the link list.
   - Text moves word for word, with everything that the user added to the section. The `---` lines between sections stay, as does text under `## Tech Stacks Per Repo` that is about no single repository.
   - Above each section's text, the file gets a copy of the `##` heading that stays in `PROJECT.md`. A repository's file starts with its block's `###` heading instead.
   - Only references change, such as "see § Local Development" or an anchor link. One whose target ends up in another file, also `PROJECT.md`, gets that file's name in front: `[setup](#local-development)` becomes `[setup](LOCAL-DEVELOPMENT.md#local-development)`.
2. **Table:** one row for each linked file, as `§ Where Sections Go` says. When `PROJECT.md` has no table, follow `./instruction-file.md`, **The table**. The question under **Show it and ask** covers it.
3. **Guide:** in each file that has the plugin's block, replace it as `./update-mode.md`, **Replacing the guide**, says.
4. **Remove** the parts in `./update-mode.md`, **Parts that are no longer written**, with their headings. `## Concurrent Session Isolation` keeps its heading and the base directory for worktrees, as the one line of `SKILL.md` Step 5. When the old text does not name one clearly, ask. A worktree layout that differs from `shared/worktree-setup.md` goes too.

**Keep what only a removed part says.** A fact that is neither elsewhere nor in `shared/worktree-setup.md` stays, in the words of the old text:

| Fact | Goes to |
|------|---------|
| About one repository, such as a relative path to another repository or how it is tagged | That repository's file, which every task in it opens |
| The same, when its details stay in `PROJECT.md` | Its block there |
| The same, for a repository with no block under `## Tech Stacks Per Repo` | A new block, placed like the others: a file with its list entry, or in `PROJECT.md` |
| The same, when the repository links to the user's own document | `PROJECT.md`, indented below that link. The document stays unchanged |
| Any other fact about the project | `ARCHITECTURE.md`, under `## Cross-Cutting Concerns`. That section in `PROJECT.md` links there, also one that is not configured or says "Not applicable" |
| The same, when `## Cross-Cutting Concerns` is left out or links to the user's own document | `ARCHITECTURE.md`, under `## Project Facts`. The section stays as it is |
| A spec location, or a note on how to read the specs, that `SPEC-MANIFEST.md` does not have | `SPEC-MANIFEST.md`, a location as a row of the `## Spec Sources` table. When the file is missing or not configured, the part stays in `PROJECT.md` |

Every file that receives a fact has a row in the table, and its "Read when" covers the fact (for `## Project Facts`, as for Cross-Cutting Concerns).

**References to removed parts.** Search `PROJECT.md`, the text that moves, the other configuration files (never `.env`) and the instruction files for references to the headings that point 4 removes, such as `§ Git Tags`, `§ PRD Files`, `§ Spec Sources` or a worktree subsection, and to subheadings that move to another file, such as `PROJECT.md#starting-infrastructure`. Propose a correction for each one in a configuration file or in a line kept in the guide. List any other one in an instruction file for the user to change, and never edit it.

**File names.** Check now whether a file that `§ Where Sections Go` names, and that this run writes, already exists. One that `PROJECT.md` does not link to is never added to. If it holds exactly what this run would write, it is left from an interrupted run: tell the user and reuse it. Otherwise ask for another name. In a file that `PROJECT.md` does link to, do not add a section whose heading and exact text it already holds, from an interrupted run: tell the user.

### 2. Show it and ask

Show:

- the new `PROJECT.md`
- the list of files, new and changed, with what each gets. For an existing file, show the added lines
- in full, every line that would be gone: each line of `PROJECT.md` that will be in no file, also one that only changes, and the guide's lines as **Replacing the guide** says
- each reference to a removed part, with its proposed correction, or as one for the user to change
- for a worktree layout of the project's own: that the skills do not follow it, and that the split removes it
- that everyone on the project needs plugin version 2.1.0 or later, because older versions are not told to open the linked files

Ask the user to accept, leave out sections, or decline. A section that is left out keeps its text in `PROJECT.md`: work out and show the result again before you write. When the user declines, change nothing.

### 3. Write, compare, then remove

In this order. `PROJECT.md` is the old text and stays unchanged until step 5.

Every copy and comparison here is a command: a file that you typed is not a copy. When a command is blocked, ask the user to allow it. When a copy or a comparison still cannot run, do not go on to step 5: undo as step 4 says, tell the user why, and stop.

1. Before you write anything, copy `PROJECT.md` with `cp` to a temporary file outside the project (`mktemp`) and confirm it with `cmp`. This copy is the old text: tell the user its path. When `mktemp` cannot write, use another folder outside the project, or ask the user for one.
2. Write the files. Copy lines with a command, such as `sed -n '<from>,<to>p'`. Overwrite no file: an existing one is only added to, as far as `§ Where Sections Go` allows. Before you append to a file, end its last line with a newline if it has none.
3. `cp` `PROJECT.md` to a second temporary file, and make its changes in that one.
4. Compare:
   - `diff` each moved part of `PROJECT.md` with the lines that its file got. Only the copied headings and the file names added to references may differ.
   - Each file has the `##` heading above each section's text, and a repository's file starts with its `###` heading.
   - `diff <CONFIG_DIR>/PROJECT.md <second file>`: each removed line must be moved, shown as gone, or replaced by a link.
   - `awk 1 <second file> <files> | grep -vxFf - <CONFIG_DIR>/PROJECT.md` prints the old lines that are in none of them. Each must be a line that the user was shown as gone.
   - When anything else differs, correct what this run wrote and compare again. If it still differs, undo: delete the files that this run created, take its lines out of the others, leave `PROJECT.md` and the guide as they are, tell the user which lines differ and which of the files you could not delete, and stop.
5. `cp` the second file over `PROJECT.md`, replace the guide, then make the accepted corrections.

Say what changed, where the copy of the old text is, and that nothing was committed.
