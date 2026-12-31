# Re-Review Sub-Agent

## Purpose

This sub-agent is dispatched by the `pw-code-review` skill orchestrator during Phase 2 (Feedback Monitoring Loop), and during Phase 1 for a CR that was reviewed before. When a CR that previously received `request_changes` has new author activity (new commits or discussion replies), the orchestrator dispatches this sub-agent with the full diff, prior review findings, and all discussion threads. The sub-agent returns a structured JSON verdict which the orchestrator posts as a new numbered round summary comment on the CR.

---

## Prompt Template

Dispatch the **Shared Prompt Template** in `./_common.md`, substituting the shared placeholders (see its **Shared Placeholder Reference Rows**) plus these Phase 2 delta values:

- `{tier key}` — `code-review-re-review` (selects the dispatch `model`; not substituted into the prompt)
- `{additional CR Details}` — one extra bullet:
  - `- **Review Round:** {review_round}`
- `{additional input sections}` — insert these two sections (after `## Linked Issue`, before `## Standards`):

  ```
  ## Previous Review Findings (Round {review_round - 1})
  {findings array from most recent review — severity, file, line, message for each}

  ## Discussion Threads
  {All discussion threads — for each thread: original comment, author, role, created_at, and any replies with their roles (developer agent, reviewer agent, or other). Include both resolved and unresolved threads. On GitHub and Gitea, also the general comments of the CR: they are not threads, so they have no id to resolve or to reply to.}
  ```
- `{review history clause}` — `, taking into account the prior review history` (the sentence reads "Review every changed file against the criteria, taking into account the prior review history.")
- `{summary guidance}` — `2-3 sentence overview focusing on what has changed since the last review and your updated assessment`
- `{additional output fields}` — insert these two fields between `findings` and `checklist`:

  ```
    "threads_to_resolve": [
      "<discussion_id of a prior inline thread whose issue has been fixed by the author>"
    ],
    "threads_to_reply": [
      {
        "discussion_id": "<id of the prior inline thread this persisting finding maps to>",
        "reply_text": "<short reply noting the issue still stands and what remains to change>"
      }
    ],
  ```
- `{additional rules (pre)}`:
  - `- For each previous "critical" or "warning" finding: if it has been addressed, add a "praise" finding acknowledging it. If it has NOT been addressed, re-raise it with the original severity (which already respects any Standards floor — do not downgrade it below that floor)`
  - `- Flag any NEW issues introduced by the author's changes that were not present in the previous review`
- `{additional rules (post)}`:
  - `- Do NOT re-flag issues that have been resolved`
  - ``- For `threads_to_resolve`: examine the discussion threads provided. For each inline thread that a reviewer agent started (the role of its first comment) where the issue has been fixed by the author, include that thread's `discussion_id` (from the discussion object's `id` field) in the `threads_to_resolve` array. Only include threads that are genuinely resolved — do not include threads where the issue persists``
  - ``- For `threads_to_reply`: for each finding that **persists** from a prior round and still maps to an inline thread that a reviewer agent started, add `{discussion_id, reply_text}` so the orchestrator replies to that thread instead of opening a duplicate. Use the thread's `id` field. Omit a finding here if it maps to no such thread (e.g. the line moved) — the orchestrator posts a new inline comment for those. A given thread appears in `threads_to_resolve` or `threads_to_reply`, never both.``

---

## Placeholder Reference

Uses the **Shared Placeholder Reference Rows** in `./_common.md`, plus these Phase 2-only placeholders:

| Placeholder | Source | Description |
|---|---|---|
| `{review_round}` | Orchestrator fills in from tracking list | Current review round number (incremented before dispatch) |
| `{findings array from most recent review}` | Orchestrator fills in from prior round's sub-agent output, or in Phase 1 from the last summary | severity, file, line, message for each finding from round `{review_round - 1}` |
| `{discussion threads}` | Orchestrator fills in from `GET_CR_DISCUSSIONS`, on GitHub and Gitea also from `GET_CR_COMMENTS` | All threads: original comment, author, role (`SKILL.md` Phase 2 step 4e), created_at, and any replies with their roles (resolved and unresolved); on GitHub and Gitea also the general comments |
