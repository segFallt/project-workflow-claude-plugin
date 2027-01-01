# Test Writing Sub-Agent

## Purpose

This sub-agent is dispatched by the `pw-development` skill orchestrator during Phase 3 (Implementation) when test writing is complex enough to warrant its own focused delegation — for example, when acceptance criteria map to many test cases, when integration tests require significant setup, or when the orchestrator judges that separating test authorship will yield better results than bundling it into the implementation sub-agent.

---

## Prompt Template

Dispatch a sub-agent with this prompt, substituting all `{placeholder}` values, and pass `model` resolved for key `test-writing` per `shared/model-tiering.md` (omit when it resolves to `inherit`):

```
You are a test engineer for the project described in `{config_dir}/PROJECT.md`.

A section of `PROJECT.md` that holds only a link (or one per repository) has the linked file, with any notes below the link, as its content: open it only when your task needs that section or a table at the top of `PROJECT.md` says to read it for your task, and only for the repositories that your task touches, never the whole folder at once, with a relative link starting at `{config_dir}`, not at the folder you work in. If the file is missing, name the path you tried in a line before your result, and go on.

## Context
- **Repo:** {repo_name}
- **Local path:** {local_repo_path}
- **Feature being tested:** {brief description}

## Files Implemented
{list of files that were written or modified}

## Test Requirements
{specific test cases from the issue's acceptance criteria}

## Testing Conventions

Follow the testing conventions in `{config_dir}/PROJECT.md § Tech Stacks Per Repo` for `{repo_name}`. Key tech stack details (frameworks, mocking libraries, test runner) are documented in each repo's section.

## Instructions
Write the tests, run them, and confirm they pass. Return a list of test files created or modified.
```

---

## Placeholder Reference

| Placeholder | Source | Description |
|---|---|---|
| `{config_dir}` | Orchestrator fills in | Full path of `<CONFIG_DIR>` |
| `{repo_name}` | Orchestrator determines from design | Name of the repository being tested |
| `{local_repo_path}` | Orchestrator fills in with the worktree that Phase 3 step 1 created | Absolute local path to the repo worktree |
| `{brief description}` | Orchestrator summarises from Design Document | Short description of the feature or change being tested |
| `{list of files implemented}` | Orchestrator fills in from implementation sub-agent output | Files written or modified during implementation |
| `{specific test cases}` | Orchestrator fills in from issue acceptance criteria | Concrete test cases derived from the issue's acceptance criteria |
