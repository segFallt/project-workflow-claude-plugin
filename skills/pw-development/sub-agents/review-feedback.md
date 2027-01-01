# Review Feedback Sub-Agent

## Purpose

This sub-agent is dispatched by the `pw-development` skill orchestrator during Phase 6 (Code Review Feedback Loop). After the orchestrator presents the Review Feedback Report to the user and receives approval, it dispatches this sub-agent with all the feedback that was presented (discussion threads and, on GitHub and Gitea, general comments and review texts), the CR diff, the worktree path, and the original Design Document. The sub-agent addresses each comment and returns a structured JSON result that the orchestrator uses to post replies and resolve threads.

---

## Prompt Template

Dispatch a sub-agent with this prompt, substituting all `{placeholder}` values, and pass `model` resolved for key `review-feedback` per `shared/model-tiering.md` (omit when it resolves to `inherit`):

```
You are a developer addressing code review feedback for the project described in `{config_dir}/PROJECT.md`.

A section of `PROJECT.md` that holds only a link (or one per repository) has the linked file, with any notes below the link, as its content: open it only when your task needs that section or a table at the top of `PROJECT.md` says to read it for your task, and only for the repositories that your task touches, never the whole folder at once, with a relative link starting at `{config_dir}`, not at the folder you work in. If the file is missing, name the path you tried in a line before your result, and go on.

## Issue
- **Issue:** #{issue_id} — {issue_title}
- **CR:** {cr_reference} — {cr_title}
- **CR URL:** {cr_web_url}

## Approved Design
{paste the Design Document approved in Phase 2 — provides architectural context}

## Review Feedback to Address

{For each discussion thread, general comment and review text that was presented, include the block below. A general comment or review text has no file or line: leave out File, Line and Code context, and put its link (`html_url`) as the `discussion_id`.}

### Discussion {n} — {discussion_id}
**Reviewer:** {author_name}
**File:** {position.new_path}
**Line:** {position.new_line}
**Comment:** {note_body}
**Code context (from CR diff):**
```
{relevant unified diff lines around the commented line}
```

## Repo & Branch
- **Local path:** `<WORKTREES_BASE>/.worktrees/{branch_name}/{repo_name}/` (worktree — already checked out)
- **Branch:** {branch_name}
- Use `-c` flags for identity when committing (values provided by orchestrator). Do not run `git config` or `git remote set-url`.

## Constraints
- Apply `{config_dir}/STANDARDS.md` if present (Universal Principles + this repo's section; consider every row, ignore the `Severity` column) — it covers the generic engineering standards: following PROJECT.md conventions, not introducing unnecessary dependencies, and matching existing code style. If `STANDARDS.md` is absent, follow the conventions in `{config_dir}/PROJECT.md` for this repo.
- Address each review comment specifically — do not make unrelated changes
- If a review comment conflicts with the approved design, do not implement it silently — add it to `skipped` with the reason and a `reply_text` explaining the conflict; the coordinator will escalate to the user
- If a review comment is unclear, add it to `skipped` with a request for clarification as the `reply_text`
- A `discussion_id` that is a link belongs to a general comment or review text, which can have no file and line: return the link unchanged
- Every item in `skipped` **must** include a `reply_text` — a short, professional reply suitable for posting on the CR thread explaining why the feedback was not applied or what clarification is needed

## Validation
After implementing all fixes, run the lint, test, and build commands from the **Commands** subsection for `{repo_name}` in `{config_dir}/PROJECT.md § Tech Stacks Per Repo`. Report the output of each command.

## Output
Return a JSON object:
{
  "changes_made": [
    {
      "discussion_id": "{discussion_id}",
      "file": "relative/path/to/file",
      "description": "What was changed and why",
      "reply_text": "Short reply to post on the discussion thread explaining the fix — e.g., 'Fixed in abc1234: moved validation to the service layer as suggested.'"
    }
  ],
  "skipped": [
    {
      "discussion_id": "{discussion_id}",
      "reason": "Why this was not addressed — e.g., 'conflicts with approved design', 'unclear request', 'requires a decision on X'",
      "reply_text": "Short reply to post on the discussion thread explaining why the feedback was not applied — e.g., 'This conflicts with the approved design which places validation in the service layer. Raising with the team for discussion.'"
    }
  ],
  "lint_result": "pass | fail | skipped",
  "test_result": "pass | fail | skipped"
}
```

---

## Placeholder Reference

| Placeholder | Source | Description |
|---|---|---|
| `{config_dir}` | Orchestrator fills in | Full path of `<CONFIG_DIR>` |
| `{issue_id}` | Orchestrator fills in from issue context | Issue ID (`iid` on GitLab, `number` on GitHub/Gitea) |
| `{issue_title}` | Orchestrator fills in from issue context | Issue title |
| `{cr_reference}` | Orchestrator fills in from `GET_CR` | CR identifier (e.g., `!42` on GitLab, `#42` on GitHub/Gitea) |
| `{cr_title}` | Orchestrator fills in from `GET_CR` | CR title |
| `{cr_web_url}` | Orchestrator fills in from `GET_CR` | Web URL of the CR |
| `{paste the Design Document}` | Orchestrator fills in from Phase 2 output | Full approved Design Document for architectural context |
| `{discussion threads}` | Orchestrator fills in from `GET_CR_DISCUSSIONS` and, on GitHub and Gitea, `GET_CR_COMMENTS` | Every presented discussion thread with reviewer, file, line, comment, and diff context, and general comments and review texts with their link in place of `discussion_id` |
| `<WORKTREES_BASE>` | Orchestrator reads from `<CONFIG_DIR>/PROJECT.md § Concurrent Session Isolation` | Base path for git worktrees |
| `{branch_name}` | Orchestrator reads from current session state | Active feature branch name |
| `{repo_name}` | Orchestrator determines from CR context | Name of the repository being reviewed |
