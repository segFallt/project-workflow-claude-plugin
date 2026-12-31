## File Generation Rules (Reference)

These rules apply to all generated files:

### Required Section Headings

The following headings in `PROJECT.md` are read by other skills and **must appear exactly as written** (including capitalization and spacing), also when the section is only a link:

- `## Overview`
- `## Source Control`
- `## Repository Locations`
- `## Repository Dependency Order`
- `## Container Registry`
- `## Tech Stacks Per Repo`
- `## Cross-Cutting Concerns`
- `## Domain Concepts`
- `## Work Item Conventions`
- `## Agent Model Tiering`
- `## API Endpoints`
- `## Database Schema`
- `## Concurrent Session Isolation`
- `## Local Development`
- `## Design Documentation`

`STANDARDS.md` must have `## Universal Principles` and one `## {repo_name}` section per repo.

`SPEC-MANIFEST.md` must have `## Spec Sources`, `## Extraction Rules`, `## Test ID Prefixes`, `## Feature Priorities`, `## Deduplication Rules`.

> The documentation profile and docs root are `###` **subsections** under the existing `## Design Documentation` heading — they add no new `##` heading, so the required-headings list above is unchanged.

### Version Stamp Format

Always place `<!-- pw-version: 1.7.0 -->` as the **first line** of every generated config file, except the files that sections go to (`./section-templates.md § Where Sections Go`), which follow the stamp of `PROJECT.md`. This enables update mode detection and template version tracking.

### Not-Configured Marker

For skipped sections — and wherever the skeletons above write `{not-configured stanza}` — use exactly these two lines:
```
<!-- not-configured -->
> This section has not been configured yet. Run the `pw-init` skill to set it up.
```

This marker is detected by Update Mode to identify unconfigured sections.

### Gitignore Rule

Ensure the project-root `.gitignore` contains `.state-tracking/` so runtime state files are never accidentally committed: if `.gitignore` exists but lacks the line, append it; if it does not exist, create it with this single line. Do NOT remove or modify any other pre-existing lines. An added line starts on a line of its own and ends with a line break. This is idempotent and safe to run repeatedly.

### Credential File Rule

Keeps the credential file, which holds the access token, out of git. Never open or print the file. `<folder>` is the folder that holds it and `<name>` is its file name. Git runs in `<folder>`, because a submodule or nested repository does not use the rules of the project root. The **path line** is the file's path from the project root without a leading `./` (git never matches a rule such as `./.env`).

**Test:**

1. `git -C <folder> ls-files --error-unmatch -- <name>` ends with `0` for a tracked file and `1` for an untracked one.
2. `git -c core.excludesFile=/dev/null -C <folder> check-ignore -q --no-index -- <name>` ends with `0` when a rule covers the file and `1` when none does. Keep `--no-index`, or a tracked file never counts as covered. The `-c` option leaves out the user's global rules, which do not protect teammates.
3. Any other exit code, from either command: run `LC_ALL=C git -C <folder> rev-parse --is-inside-work-tree`. When it says `not a git repository (or any`, the file counts as covered only if the project-root `.gitignore` has the path line. In all other cases, such as `detected dubious ownership`, show git's message, add no rule and write no token.

**Tracked file:** tell the user that an ignore rule does not help for a tracked file, and that a pushed token must be replaced. Give the command `git -C <folder> rm --cached -- <name>` to stop tracking it, say that teammates lose their copy of the file when they pull that change, and do not run it. Write no token to the file: the other way to provide one is the `API_TOKEN_ENV_VAR` environment variable. A missing rule is still added, so that the file is not added again later.

**Add the rule** when the file is not covered:

- Append the path line to the project-root `.gitignore`, unless that line is already there. Create `.gitignore` if there is none. The line starts on a line of its own and ends with a line break. Change no other line.
- In a repository, run command 2 again. If git still does not ignore the file, for example because of a `.gitignore` in a subfolder, say so and write no token.
- The project-root `.gitignore` cannot name a file outside the project folder, so add no rule for one. If it is in a repository and not ignored, tell the user to add a rule there, and write no token.
