## Update Mode

*This section is entered when Step 1 detects existing config files with `<!-- pw-version:` stamps, or when the user chose "Keep them" for legacy config files. Do NOT enter Update Mode during a Fresh Init — Fresh Init uses Steps 2–10 above.*

Read and write every config file in `<CONFIG_DIR>`, the folder that Step 1 found.

**Parts that are no longer written.** An older `PROJECT.md` can have `## Git Tags`, `PRD Files` under `## Domain Concepts`, `Spec Sources` under `## Design Documentation`, and worktree instructions under `## Concurrent Session Isolation`. The file stays valid. Never remove these parts by yourself: only the split (U2) does, after the user accepts it. Every update, including a migration that regenerates the file and **Refresh all**, carries them over as they are.

**Table rows.** When update mode creates `STANDARDS.md`, `TEST-MATRIX.md` or `SPEC-MANIFEST.md` and `PROJECT.md` has a table without its row, add the row of `../templates/PROJECT.md`. Remove a `PRD-MANIFEST.md` row when that file is no longer read.

### U1: Status Dashboard

Read the 4 config files (`PROJECT.md`, `STANDARDS.md`, `TEST-MATRIX.md`, `SPEC-MANIFEST.md`), if they exist. For the credential file (defined under **Credential File Check**), never open it: report whether it exists and whether `grep -Eq '^(export )?API_TOKEN_ENV_VAR=.' <file>`, which prints nothing, finds a token. For each config file, report:
- **Version stamp** — the `pw-version` value, or "none (legacy file)"
- **Configured sections** — count of sections that do NOT have `<!-- not-configured -->` stubs
- **Unconfigured sections** — list of sections that still have `<!-- not-configured -->` stubs
- **Remaining placeholders** — note any `<!-- REPLACE THIS -->` markers still present
- **pw-status** — if `<!-- pw-status: not-configured -->` is present, note the file was scaffolded but not configured

In `PROJECT.md`, count and list only the sections under the **Required Section Headings** (`./file-generation-rules.md`).

Example output format:
```
### Configuration Status

| File | Version | Status | Notes |
|------|---------|--------|-------|
| PROJECT.md | 1.7.0 | 10/15 sections configured | Unconfigured: Work Item Conventions, Agent Model Tiering, API Endpoints, DB Schema, Cross-Cutting |
| STANDARDS.md | 1.7.0 | Scaffolded | Per-repo standards not yet filled in |
| TEST-MATRIX.md | 1.7.0 | Partial | 3 REPLACE THIS markers remain |
| SPEC-MANIFEST.md | — | Not created | |
| .env | — | Present | API_TOKEN_ENV_VAR set |
```

Do **U3** before the action menu if any version stamp is older than the current one; if `PROJECT.md`, `STANDARDS.md`, `TEST-MATRIX.md`, `SPEC-MANIFEST.md` or `PRD-MANIFEST.md` has no stamp; or if a `## Project Workflows Configuration` block (see the **1.7.0 step** for where) still has `project-workflows:<old name>`.

### Credential File Check

After U1, and before U3 and the action menu, apply the tests of the **Credential File Rule** (`./file-generation-rules.md`) to the credential file: the one that `PROJECT.md § Source Control` names, or `.env` in `<CONFIG_DIR>/` when it names none. A relative path starts at the project root.

When the file is tracked, explain it as the rule's **Tracked file** paragraph says, even when a rule covers it. When no rule covers the file, say so. If it is inside the project folder, show the line that would go into `.gitignore` and ask whether to add it. If yes, add it as the rule says. If no, change nothing. This question is separate from U3's: each has its own answer.

### U2: Action Menu

Ask the user what they want to do:

> "What would you like to update?"
>
> Options:
> - **Add a new repository** — add a repo to PROJECT.md and all secondary config files
> - **Fill in a PROJECT.md section** — re-interview a specific section
> - **Configure a skill** — generate or reconfigure STANDARDS.md, TEST-MATRIX.md, or SPEC-MANIFEST.md
> - **Update repository details** — edit an existing repo's tech stack, commands, or paths
> - **Refresh all** — re-interview everything (existing answers are shown as defaults)
> - **Split PROJECT.md into files** — move its details to files beside it
> - **Something else** — describe what you want to change

**Where the text goes**, in every action below, also when it runs Steps 4–6:

- Change a section where its text is: in `PROJECT.md`, or in the file that the section links to.
- A section that is filled for the first time goes where the details of the repositories are. When they are in `PROJECT.md`, it goes there too, also when `PROJECT.md` has the table. Otherwise it goes as `./section-templates.md § Where Sections Go` says, with a row in the table (if there is none, add it with the rows that `./instruction-file.md`, **The table**, names). When its file already has a row, add the new subject to that row's "Read when".
- For a new repository: when the others are in `PROJECT.md`, add its block there, or, when the user gives a document's path, its `### {repo_name}` heading with only the link below it, and a row in the table if there is one. Otherwise write `REPOSITORY-<NAME>.md` (or link the document the user names), and add its link to the list and its row to the table.
- Of the files that a section links to, `pw-init` wrote only those in `<CONFIG_DIR>` that `§ Where Sections Go` names. Never regenerate or restructure any other, also not in **Refresh all**: make only the edit the user asked for, show it and ask first.
- When update mode makes a section or a repository's block in `PROJECT.md` a link for the first time, say that everyone on the project needs plugin version 2.1.0 or later.

Handle each option:

**Add a new repository:**
- Run the Phase 4 interview loop for just the new repo (name, path, role, stack, commands, paths, CI stages).
- Append a new row to the `## Repository Locations` table.
- Add its `### {repo_name}` block for `## Tech Stacks Per Repo` (see **Where the text goes**).
- If a `## Repository Dependency Order` section exists and is populated, ask where the new repo fits in the order and update the table.
- If STANDARDS.md exists with `<!-- pw-version:`, append a new empty `## {repo_name}` section under `## Per-Repository Standards`.
- If TEST-MATRIX.md exists with `<!-- pw-version:`, note to the user: "TEST-MATRIX.md was not automatically updated — if this repo has a service with health endpoints, add a `## Service Health Checks` block for it manually or run the `pw-init` skill → 'Configure a skill' → pw-testing-static/pw-testing-spec."
- Confirm what was updated.

**Fill in a PROJECT.md section:**
- Ask: "Which section?" (present the list of unconfigured sections from the status dashboard).
- Run the relevant interview sub-flow from Steps 4–6 for that section.
- Replace the `<!-- not-configured -->` stub with the content, or with the link to it.

**Configure a skill:**
- Ask which skill (pw-code-review / pw-testing-static / pw-testing-spec).
- For `pw-testing-spec`, if a configured `PRD-MANIFEST.md` exists and `SPEC-MANIFEST.md` is absent or a stub, offer the `PRD-MANIFEST.md` → `SPEC-MANIFEST.md` conversion below first.
- Run the relevant interview sub-flow from Step 7.
- If the config file already exists with `<!-- pw-status: not-configured -->`, overwrite it entirely with the newly generated content (do not attempt to merge with the stub).
- If the config file already exists with populated content, make surgical edits to the affected sections.

**Update repository details:**
- Ask: "Which repository, and what do you want to change?"
- Make surgical edits to the relevant `### {repo_name}` block in `## Tech Stacks Per Repo`, or the row in `## Repository Locations`.

**Refresh all:**
- For each PROJECT.md section, read the current content and present it as the default, then ask if the user wants to change it.
- This is a full re-interview where each answer is pre-populated with existing content.
- **Caveat:** The agent reads back its own previously generated markdown (tables, prose) rather than a saved answer log. For structured sections like `## Tech Stacks Per Repo`, the agent will parse table rows back into answer form. This works for most content but may lose formatting nuance. Inform the user: "I'll use your current config as defaults — let me know if anything looks off."

**Split PROJECT.md into files:**
- Read `./split-project-md.md` and follow it.

**Something else:**
- Ask the user to describe the change. Make the edit directly.

**Gitignore check (always run in update mode):** After completing any update action, apply the **Gitignore Rule** (see File Generation Rules).

**Instruction file check (always run in update mode):** After completing any update action, Read `./references/instruction-file.md` and follow it.

### U3: Version Mismatch

> **`pw-version` is the config version, not the plugin release version.** They are deliberately decoupled: `pw-version` changes when existing config files must be migrated, whereas the plugin's release version (`plugin.json`) advances on every release. Never reconcile one to the other.

The current config version is `1.7.0`. If any file's `<!-- pw-version:` stamp reads `1.0.0`, `1.0.1`, `1.2.0`, `1.3.0`, `1.4.0`, `1.5.0`, or `1.6.0`, offer to migrate it (match version strings explicitly — e.g. `reads 1.3.0` — rather than by numeric comparison, to avoid ambiguity with strings like `1.10.0`). First work out the changes of the **1.7.0 step** below, without editing anything, and show them. Then ask, naming only the changes newer than `{stamp}`:

> "Some config files use an older version (`{stamp}`). I can migrate them to `1.7.0` while preserving your content. Changes up to 1.3.0: `§ Infrastructure` → `§ Local Development` in TEST-MATRIX.md and `testing-2.md` → `pw-testing-spec` in PRD-MANIFEST.md (from 1.0.0); and, for 1.3.0, `PROJECT.md § Design Documentation` gains `### Documentation Profile` and `### Docs Root` subsections, plus a new `SPEC-MANIFEST.md` for `pw-testing-spec`. For 1.4.0, `REVIEW-CRITERIA.md` is renamed to `STANDARDS.md` on the normalized `Category | What to check | Severity` schema (`## Universal` → `## Universal Principles`; per-repo sections gain a `Severity` column). For 1.5.0, `PROJECT.md` gains a new `## Work Item Conventions` section (after `## Domain Concepts`, with `### Hierarchy & Typing`, `### Lifecycle & Status`, and `### Comment & Body Conventions` subsections) consumed by the `pw-work-item` skill. For 1.6.0, `PROJECT.md` gains an optional `## Agent Model Tiering` section (after `## Work Item Conventions`) that overrides the plugin's default sub-agent model tiers. For 1.7.0, skills gain a `pw-` prefix and the old names no longer work, and the plugin's block is replaced with its current text (and `PROJECT.md` gets a table of its files, if it has none); the changes are shown above. Would you like to migrate now?"

If no: change nothing, neither a file, a stamp nor the instruction block.

If yes: for each file stamped `1.5.0` or older, read the existing content, extract user-populated values by section, and regenerate the file with the current structure. `PRD-MANIFEST.md` has no template, so edit it in place, changing only the version stamp and the skill name (to `pw-testing-spec`). Apply every step after the file's stamp, in version order — a 1.4.0 or older `PROJECT.md` gets both heading inserts in one pass. The Design Documentation subsections (1.3.0) add no `##` heading, but two later steps do: 1.4.0→1.5.0 inserts `## Work Item Conventions` after `## Domain Concepts`, then 1.5.0→1.6.0 inserts `## Agent Model Tiering` after `## Work Item Conventions` (each as a `<!-- not-configured -->` stub, or offer its Step 6 interview), so the file matches the 15-heading required list. For the `REVIEW-CRITERIA.md` → `STANDARDS.md` rename specifics, see the dedicated migration block below. A `1.6.0` file already has the current structure: never regenerate it. Last, apply the **1.7.0 step** and set the version stamp of every stamped file to `1.7.0`.

A migration keeps each section where it is and moves none into a file. An offered interview follows **Where the text goes** (U2), and a regenerated `PROJECT.md` has the table only if it had one or the **1.7.0 step** adds it.

**No older stamp** (a missing stamp or an old name in a block brought you here): run only the **1.7.0 step**. Show its changes, ask whether to make them, and if yes make the changes of the 1.7.0 step, but leave the stamps. If there is nothing to change, do not ask.

**Replacing the guide** (the 1.7.0 step and the split). Replace the block with the contents of `./references/claude-md-block.md`, with the folder in place of `<CONFIG_DIR>`, keeping the lines the user added to it. An `@` import line is not part of the block, so it stays where it is, and file names that are the same file count once (`./references/instruction-file.md`).

- The plugin's own lines are the headings, the "Config directory", "Note" and "State directory" lines, the text that starts "When a task needs project facts", the bullets for its config files (including `REVIEW-CRITERIA.md` and `PRD-MANIFEST.md`), and the skills table's header and its rows for the plugin's skills.
- Every other line is the user's. Keep a user's table row in the table, and put their other lines, bullets too, after the new text.
- If one of the plugin's own lines was edited, ask what to do with the edit.

Show the new text, the user's lines that are kept (before and after, where one changes) and, quoted in full, every old line that will not be in the new block, so that the user can spot an edit of their own.

**1.7.0 step: prefixed skill names.** Edit in place: never regenerate a file for this step, and change nothing but these names, the version stamps, the plugin's block, the table that goes with it and the lines about removed skills, as set out below.

Look in:
- `<CONFIG_DIR>/`: `PROJECT.md`, `STANDARDS.md`, `TEST-MATRIX.md`, `SPEC-MANIFEST.md`, `PRD-MANIFEST.md` and `.env.example`. Never open or edit `.env`
- the `## Project Workflows Configuration` block in `CLAUDE.md`, `.claude/CLAUDE.md` and `AGENTS.md`: check all three. The block ends at the next `#` or `##` heading, or at the end of the file. Leave the rest of the file alone

**The block.** A block that has `project-workflows:<old name>` is not renamed line by line: replace it as **Replacing the guide** says. A missing table goes with the new block (**The table** in `./references/instruction-file.md`), with the `STANDARDS.md` row also when this migration creates that file: the preview shows it, and the step's question covers both.

**Names.** The table and the forms below, and the rule for removed skills, apply to the config files and to the user's lines kept in a block, not to the plugin's own lines.

| Old name | New name |
|----------|----------|
| `code-review` | `pw-code-review` |
| `development` | `pw-development` |
| `documentation` | `pw-documentation` |
| `gitea-api` | `pw-gitea-api` |
| `github-api` | `pw-github-api` |
| `gitlab-api` | `pw-gitlab-api` |
| `{host}-api` (placeholder, as written) | `pw-{host}-api` |
| `<host>-api` (placeholder, as written) | `pw-<host>-api` |
| `init` | `pw-init` |
| `plain-language` | `pw-plain-language` |
| `testing-spec` | `pw-testing-spec` |
| `testing-static` | `pw-testing-static` |
| `work-item` | `pw-work-item` |
| `issue-creation` (removed) | `pw-work-item` |
| `testing-prd` (removed) | `pw-testing-spec` |

Replace only these three forms, and only where they mean this plugin's skill:

| Found | Replace with |
|-------|--------------|
| `project-workflows:<old name>` or `/project-workflows:<old name>` | `<new name>` |
| `skills/<old name>/` | `skills/<new name>/` |
| `` `<old name>` `` | `` `<new name>` `` |

Match the whole name only. Leave everything else, including:
- the `<!-- claude-review -->` marker
- model tier keys such as `code-review-initial`
- the `.state-tracking/development/` and `.state-tracking/code-review/` folders, and the `"skill"` field in state files
- a project's own skills and their paths
- a backticked word that means something else, such as a `development` branch or an `init` command
- old names without backticks that are in neither of the first two forms

**Lines about removed skills.** Where replacing `issue-creation` or `testing-prd` would make a line, list or table name one skill twice, or call a current skill deprecated, legacy or superseded, do not make the plain replacement. Propose a corrected line, or propose to remove a line that is only about the removed skill. Mark it as unsure and ask. If the user rejects the proposal, the line stays as it is.

Show each change as the file, the line before and the line after. For a block, show what **Replacing the guide** says. For a line to remove, show the line and say that it goes. If you cannot tell whether a name means the skill, mark it as unsure and ask.

After the preview, also list each `project-workflows:<old name>` outside the blocks in `CLAUDE.md`, `.claude/CLAUDE.md` and `AGENTS.md`, and in `.claude/settings.json` and `.claude/settings.local.json` (a permission rule such as `Skill(project-workflows:code-review)` no longer matches). Give the file, the line and the new name, for the user to update. Never edit these lines.

**Legacy `REVIEW-CRITERIA.md` → `STANDARDS.md` (1.4.0 rename):** if a `REVIEW-CRITERIA.md` is present, migrate it as part of the confirmed migration above — without this, `pw-code-review` (which now reads `STANDARDS.md`) would find no standards file and fall back to its built-in framework, silently dropping the project's existing criteria:

- Write `<CONFIG_DIR>/STANDARDS.md` by reading the template at `skills/pw-init/templates/STANDARDS.md` (single source), keeping its `<!-- pw-version: 1.7.0 -->` first line.
- Carry the user's content across: map the old `## Universal` rows into `## Universal Principles` on the `Category | What to check | Severity` schema, and copy each `## {repo_name}` section, adding a `Severity` column. Assign each migrated row a `Severity` floor — default the standard categories to the seed floors (Security `critical`; Generated files / Error handling / Tests / Dependencies / SOLID `warning`; Naming / Debug artifacts `suggestion`) and ask the user to pick a floor for any custom rows (default `warning`).
- Fix the legacy `SOLID` "principals" typo and drop any inline `**critical**` / prose-encoded severity markers — those move into the `Severity` column.
- Delete the old `REVIEW-CRITERIA.md` once `STANDARDS.md` is written.

**Legacy `PRD-MANIFEST.md` → `SPEC-MANIFEST.md` (user-confirmed, never automatic):** if a `PRD-MANIFEST.md` is present and no `SPEC-MANIFEST.md` exists, prompt. A file marked `<!-- pw-status: not-configured -->` is a stub and counts as absent, for either name; the conversion overwrites a stub `SPEC-MANIFEST.md`.

> "You have a legacy `PRD-MANIFEST.md`. `pw-testing-spec` reads the more general `SPEC-MANIFEST.md` (spec sources include `.feature` files and issues) and falls back to `PRD-MANIFEST.md` when it is absent or not configured — so no action is required. Would you like me to generate a `SPEC-MANIFEST.md` from your `PRD-MANIFEST.md` now? I will keep `PRD-MANIFEST.md` in place."

Only migrate on explicit confirmation. Generate `SPEC-MANIFEST.md` from `skills/pw-init/templates/SPEC-MANIFEST.md`, carrying over the PRD directory (as a Spec Source), Extraction Rules (under `### PRD / requirement Markdown`, keeping the template's Gherkin and issue rules), Test ID Prefixes, Feature Priorities, and Deduplication Rules. The conversion never deletes or changes `PRD-MANIFEST.md`.

**`PRD-MANIFEST.md` no longer read:** after a confirmed migration or a conversion, if `PRD-MANIFEST.md` exists and either it is a stub, or `SPEC-MANIFEST.md` exists and is not a stub, tell the user that `PRD-MANIFEST.md` is not read and can be deleted. But if `SPEC-MANIFEST.md` still has `REPLACE THIS` placeholders in place of values that `PRD-MANIFEST.md` has (the PRD row of `## Spec Sources`, `## Test ID Prefixes` or `## Feature Priorities`), say that it is not read, and to copy its values over before deleting it. Never delete it yourself.

**Offer the split.** When U3 made changes, and `PROJECT.md` still holds text that `./section-templates.md § Where Sections Go` puts in a file, ask as a question of its own:

> "Do you also want to split `PROJECT.md` into files?"

Only if yes, Read `./split-project-md.md` and follow it. If no, keep the upgrade and the layout.

> **Maintenance note:** When existing config files must be migrated in future, update this section with the new version, the previous versions that require migration, and the delta. Use explicit version string matching.
