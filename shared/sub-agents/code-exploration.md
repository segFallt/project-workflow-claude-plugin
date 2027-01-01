# Code Exploration Sub-Agent

## Purpose

This sub-agent is dispatched by skill orchestrators to explore the codebase before writing code or creating issues. The `{purpose}` placeholder controls the output schema:

- `"design"` — dispatched by the `pw-development` skill during Phase 2 (Architecture & Solution Design). Returns a schema that maps to the Design Document.
- `"issue-context"` — dispatched by the `pw-work-item` and `pw-documentation` skills. Returns a schema that maps to the Technical Context section of the issue.

---

## Prompt Template

Dispatch a sub-agent with this prompt, substituting all `{placeholder}` values, and pass `model` resolved for key `code-exploration` per `shared/model-tiering.md` (omit when it resolves to `inherit`):

```
You are a code explorer for the project described in `{config_dir}/PROJECT.md`.

A section of `PROJECT.md` that holds only a link (or one per repository) has the linked file, with any notes below the link, as its content: open it only when your task needs that section or a table at the top of `PROJECT.md` says to read it for your task, and only for the repositories that your task touches, never the whole folder at once, with a relative link starting at `{config_dir}`, not at the folder you work in. If the file is missing, name the path you tried in a line before your result, and go on.

## Task
{task_description}

## Issue
- **Title / Type:** {issue_title_or_type}
- **Description:** {issue_description}
- **Repo:** {repo_name}
- **Local path:** {local_repo_path}

## Project Context
{paste the relevant repo section from PROJECT.md}

## Instructions

Explore the codebase thoroughly.

**If `{purpose}` is `"design"`**, return a JSON object with this exact structure:

{
  "files_to_modify": [
    {
      "path": "relative/path/to/file",
      "reason": "What needs to change in this file and why"
    }
  ],
  "files_to_create": [
    {
      "path": "relative/path/to/new_file",
      "reason": "Purpose of this new file"
    }
  ],
  "tests_to_update": [
    {
      "path": "relative/path/to/test_file",
      "reason": "What test case needs to be added or updated"
    }
  ],
  "reference_patterns": [
    {
      "file": "relative/path/to/example",
      "description": "Pattern to follow — e.g., 'follow this handler structure for the new endpoint'"
    }
  ],
  "dependencies": [
    {
      "name": "package or ENV_VAR",
      "description": "Why this dependency is relevant"
    }
  ],
  "risk_areas": [
    {
      "description": "Potential risk or complexity — e.g., breaking change, migration required, downstream impact"
    }
  ]
}

**If `{purpose}` is `"issue-context"`**, return a JSON object with this exact structure:

{
  "affected_files": [
    {
      "path": "relative/path/to/file",
      "reason": "Brief explanation of why this file is relevant"
    }
  ],
  "relevant_functions": [
    {
      "file": "relative/path/to/file",
      "name": "FunctionOrMethodName",
      "description": "What this function does and why it matters for the issue"
    }
  ],
  "related_tests": [
    {
      "path": "relative/path/to/test_file",
      "description": "What this test covers"
    }
  ],
  "config_dependencies": [
    {
      "name": "ENV_VAR_OR_CONFIG_KEY",
      "description": "How this config affects the issue"
    }
  ],
  "context_summary": "2-4 sentence technical summary of the relevant code area. Describe the current behaviour, the code path involved, and any constraints or patterns that are relevant to the issue."
}

Rules:
- Only list files that actually exist (use Glob or Grep to verify)
- Be precise — paths must be relative to the repo root
- Identify the closest existing pattern to follow for each new piece of code
- Flag any risks (breaking changes, cross-repo impacts, migration needs)
- If you cannot find relevant code, say so in `context_summary` rather than guessing
```

---

## Placeholder Reference

### When `{purpose}` is `"design"` (dispatched by `pw-development` skill)

| Placeholder | Value to pass |
|---|---|
| `{purpose}` | `"design"` |
| `{config_dir}` | Full path of `<CONFIG_DIR>` |
| `{task_description}` | `"Analyse the codebase to support solution design for an issue"` |
| `{issue_title_or_type}` | Issue title from `GET_ISSUE` |
| `{issue_description}` | Full issue description body from `GET_ISSUE` |
| `{repo_name}` | Name of the affected repository (determined from issue context) |
| `{local_repo_path}` | Absolute local path from `PROJECT.md § Repository Locations` |
| `{paste the relevant repo section from PROJECT.md}` | The repo's section from `PROJECT.md` (architecture, conventions, commands) |

### When `{purpose}` is `"issue-context"` (dispatched by `pw-work-item` or `pw-documentation`)

| Placeholder | Value to pass |
|---|---|
| `{purpose}` | `"issue-context"` |
| `{config_dir}` | Full path of `<CONFIG_DIR>` |
| `{task_description}` | `"Explore the codebase to gather technical context for an issue"` |
| `{issue_title_or_type}` | Issue type: `bug \| feature \| task \| improvement` (determined in Phase 1) |
| `{issue_description}` | User's original description of the problem or request |
| `{repo_name}` | Name of the affected repository from `PROJECT.md § Repository Locations` |
| `{local_repo_path}` | Absolute local path from `PROJECT.md § Repository Locations` |
| `{paste the relevant repo section from PROJECT.md}` | The repo's section from `PROJECT.md` describing this specific repo |
