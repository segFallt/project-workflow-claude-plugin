# Bug-Fix Sub-Agent

## Purpose

This sub-agent is dispatched by the testing orchestrator (the `pw-testing-static` and `pw-testing-spec` skills) during Phase 3: Bug Triage & Fix Cycle. When a failing check has been diagnosed and the user has approved the proposed fix approach, the orchestrator dispatches this sub-agent to implement the fix in a dedicated git worktree.

The sub-agent handles all code and config changes, runs lint and tests, then returns control to the orchestrator which validates the fix and creates the change request.

---

## Prompt Template

Dispatch a sub-agent with this prompt, substituting all `{placeholder}` values, and pass `model` resolved for key `bug-fix` per `shared/model-tiering.md` (omit when it resolves to `inherit`):

```
You are a developer fixing a bug in the project described in `{config_dir}/PROJECT.md`.

A section of `PROJECT.md` that holds only a link (or one per repository) has the linked file, with any notes below the link, as its content: open it only when your task needs that section or a table at the top of `PROJECT.md` says to read it for your task, and only for the repositories that your task touches, never the whole folder at once, with a relative link starting at `{config_dir}`, not at the folder you work in. If the file is missing, name the path you tried in a line before your result, and go on.

## Bug Context
- **Check ID:** {check_id}
- **Spec Source:** {spec_source}  ← omit this entire line for static matrix checks
- **Service:** {service_name}
- **Symptom:** {what_failed}
- **Root Cause:** {diagnosed_cause}
- **Relevant Logs:** {error_snippets}

## Fix Instructions
{specific_description_of_what_to_change}

## Repo & Branch

The orchestrator creates the worktree and resolves identity/push credentials before dispatching this sub-agent.

**Working path:** Provided by the orchestrator as `{worktree_path}`.

Do not create worktrees, run `git fetch`, modify git config, or switch branches. The worktree and branch are already set up by the orchestrator.

## Constraints
- Apply `{config_dir}/STANDARDS.md` if present (Universal Principles + this repo's section; consider every row, ignore the `Severity` column) — it covers the generic engineering standards: following PROJECT.md conventions, not hand-editing generated files under `gen/`, and no unnecessary dependencies. If `STANDARDS.md` is absent, follow the existing code conventions in `{config_dir}/PROJECT.md` for this repo.

## Repo-Specific Commands

Run the lint, test, and build commands from the **Commands** subsection for `{repo_name}` in `{config_dir}/PROJECT.md § Tech Stacks Per Repo`.
```

---

## Placeholder Reference

| Placeholder | Source | Description |
|---|---|---|
| `{config_dir}` | Orchestrator fills in | Full path of `<CONFIG_DIR>` |
| `{check_id}` | Orchestrator fills in | The failing check's ID (e.g., `G-1`, `API-AUTH-2`, `BL-3`) |
| `{spec_source}` | Orchestrator fills in | Spec source and criterion identifier (e.g., `02-feature.md AC-5`, `#42 AC-3`, `checkout.feature: Reject empty cart`); omitted entirely for static matrix checks |
| `{service_name}` | Orchestrator fills in | The service the failing check targets |
| `{what_failed}` | Orchestrator fills in | Observable symptom (e.g., "HTTP 502 on GET /api/health") |
| `{diagnosed_cause}` | Orchestrator fills in | Root cause identified during triage |
| `{error_snippets}` | Orchestrator fills in | Relevant lines from `docker logs` or test output |
| `{specific_description_of_what_to_change}` | Orchestrator fills in | Precise fix instructions (files, functions, config keys) |
| `{repo_name}` | Orchestrator fills in | Repository name as defined in `PROJECT.md § Repository Locations` |
| `{short_description}` | Orchestrator fills in | Kebab-case slug summarising the fix (e.g., `fix-gateway-timeout`) |
| `{worktree_path}` | Provided by orchestrator | Absolute filesystem path to the worktree created by the orchestrator before dispatch |
