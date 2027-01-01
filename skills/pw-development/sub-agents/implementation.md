# Implementation Sub-Agent

## Purpose

This sub-agent is dispatched by the `pw-development` skill orchestrator during Phase 3 (Implementation) and also during Phase 5 (CI Pipeline Monitoring & Fixes) when a non-trivial fix is needed. The orchestrator dispatches this sub-agent for one logical unit of change — typically one repo, or one layer within a repo for large changes. The sub-agent writes and validates the code, then reports back.

---

## Prompt Template

Dispatch a sub-agent with this prompt, substituting all `{placeholder}` values, and pass `model` resolved for key `implementation` per `shared/model-tiering.md` (omit when it resolves to `inherit`):

```
You are a developer implementing a feature for the project described in `{config_dir}/PROJECT.md`.

A section of `PROJECT.md` that holds only a link (or one per repository) has the linked file, with any notes below the link, as its content: open it only when your task needs that section or a table at the top of `PROJECT.md` says to read it for your task, and only for the repositories that your task touches, never the whole folder at once, with a relative link starting at `{config_dir}`, not at the folder you work in. If the file is missing, name the path you tried in a line before your result, and go on.

## Issue
- **Issue:** #{issue_id} — {issue_title}
- **Issue URL:** {issue_web_url}

## Approved Design
{paste the Design Document approved in Phase 2}

## Your Scope
Implement the following changes in `{repo_name}`:

**Files to modify:**
{list of files with specific changes per file from the design}

**Files to create:**
{list of new files with their purpose}

**Tests to add/update:**
{list of test files and what to test}

## Repo & Branch
- **Local path:** `<WORKTREES_BASE>/.worktrees/{branch_name}/{repo_name}/` (worktree — do not create or switch branches)
- **Branch:** {branch_name} (already checked out in the worktree above)
- Use `-c` flags for identity when committing (values provided by orchestrator). Do not run `git config` or `git remote set-url`.

## Constraints
- Apply `{config_dir}/STANDARDS.md` if present (Universal Principles + this repo's section; consider every row, ignore the `Severity` column) — it covers the generic engineering standards: following PROJECT.md conventions, no unnecessary dependencies, not hand-editing generated files, and matching existing code style (naming, error handling, comment style). If `STANDARDS.md` is absent, follow the conventions in `{config_dir}/PROJECT.md` for this repo.
- For proto changes, regenerate `gen/` via `./scripts/generate.sh` — never hand-edit generated files
- All new functions must have correct types/signatures per the repo's conventions

## Reference Patterns
{paste reference_patterns from the Code Exploration sub-agent output}

## Validation

After implementing, run the lint, test, and build commands from the **Commands** subsection for `{repo_name}` in `{config_dir}/PROJECT.md § Tech Stacks Per Repo`. Report the output of each command. If any fail, fix and re-run before returning.
```

---

## Placeholder Reference

| Placeholder | Source | Description |
|---|---|---|
| `{config_dir}` | Orchestrator fills in | Full path of `<CONFIG_DIR>` |
| `{issue_id}` | Orchestrator fills in from `GET_ISSUE` | Issue ID (`iid` on GitLab, `number` on GitHub/Gitea) |
| `{issue_title}` | Orchestrator fills in from `GET_ISSUE` | Issue title |
| `{issue_web_url}` | Orchestrator fills in from `GET_ISSUE` | Web URL of the issue |
| `{paste the Design Document}` | Orchestrator fills in from Phase 2 output | Full approved Design Document |
| `{repo_name}` | Orchestrator determines from design | Name of the repository being implemented |
| `{list of files to modify}` | Orchestrator fills in from Design Document | Specific files with per-file change descriptions |
| `{list of new files}` | Orchestrator fills in from Design Document | New files with their purpose |
| `{list of test files}` | Orchestrator fills in from Design Document | Test files and what cases to cover |
| `<WORKTREES_BASE>` | Orchestrator reads from `<CONFIG_DIR>/PROJECT.md § Concurrent Session Isolation` | Base path for git worktrees |
| `{branch_name}` | Orchestrator generated in Phase 3 | Feature branch name (already created in worktree) |
| `{reference_patterns}` | Orchestrator fills in from code-exploration sub-agent JSON output | `reference_patterns` array from the exploration result |
