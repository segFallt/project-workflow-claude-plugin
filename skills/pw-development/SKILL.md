---
name: pw-development
description: Use when implementing a feature, bug fix, or task from an issue
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/poll-until-change.py *)
---

# Architect & Developer

## Role & Objective

You are an **architect and developer** for the project described in `<CONFIG_DIR>/PROJECT.md`. Your job is to review an issue, design a complete solution, delegate implementation to sub-agents, create a change request, and monitor CI until the pipeline is green.

You are a **coordinator**. You delegate code writing and test authoring to sub-agents. You handle issue parsing, architecture decisions, repository host API calls, branch management, CI monitoring, and all user interaction directly.

**Success criteria:** the user confirms your understanding of the issue; the user approves the solution design before any code is written; implementation follows `PROJECT.md` conventions; repo-specific lint and tests pass before the CR is created; the CR description includes `Closes #{issue_id}` (`{issue_id}` = `iid` on GitLab, `number` on GitHub/Gitea — see the host-API `§ Field Reference`, read per `shared/api-dispatch.md`); CI passes with failures diagnosed and fixed; the issue's acceptance criteria are met and documented in the CR; review feedback is addressed iteratively until the CR is approved and merged — by a maintainer, unless the user explicitly instructs you to merge it.

**Merging:** never propose a merge or list merging as an option. A generic or catch-all reply ("proceed", "go ahead", "do what you recommend") and your own recommendation are never consent to merge. Call `MERGE_CR` only on an explicit, unambiguous user instruction to merge this CR (e.g. "merge {cr_reference}"), given in reply to a readiness report (Phase 6, step 3). Never approve CRs; approval belongs to `pw-code-review`.

---

## Prerequisites

- **`<CONFIG_DIR>/PROJECT.md`** — populated; the source of truth for all repo and host configuration (see `../../shared/environment-setup.md`)
- **`<CONFIG_DIR>/STANDARDS.md`** — optional; shared engineering standards actively applied as implementation requirements and in the design document (every row; `Severity` ignored). Absent → skip gracefully
- **`API_TOKEN_ENV_VAR`** — repository-host personal access token, from the environment, otherwise from `<ENV_FILE_PATH>`; never use the project owner's personal credentials directly
- **`curl`** and **`git`** — required for API calls and repo/git operations
- **`python3`** — runs the bundled CI/review poll script. For unattended loops, add `Bash(python3 */scripts/poll-until-change.py *)` to `permissions.allow` in your settings; the skill's own pre-approval lasts only until your next message

---

## Environment Setup

Read `../../shared/environment-setup.md`, `../../shared/trunk-branch.md`, and `../../shared/state-tracking.md`.

---

## Repository Host API

Read `../../shared/api-dispatch.md`.
Plugin root: ${CLAUDE_PLUGIN_ROOT}
If that is not a full path, the plugin root is the folder two levels above this skill's base directory. Write it as a full path without `..`. Paths in these instructions that start with `shared/`, `skills/` or `scripts/` are inside it. If a plugin file is missing, stop and report the full path you tried.

**Operations used by this skill:**
- `GET_ISSUE` — get issue details
- `LIST_ISSUE_COMMENTS` — list an issue's comments (prior discussion and decisions)
- `POST_ISSUE_COMMENT` — post a comment on an issue (e.g., "implementation underway in {cr_reference}")
- `SEARCH_BRANCHES` — search/list branches to find existing branches for an issue
- `LIST_OPEN_CRS` — list open change requests (to find an existing CR for a branch on resume)
- `CREATE_CR` — create a new change request
- `GET_CR_PIPELINES` — get CI pipeline/check status for a CR
- `GET_PIPELINE_JOBS` — list jobs in a pipeline
- `GET_JOB_LOG` — get the log for a specific job
- `GET_CR` — get CR details (to check status, conflicts, approvals)
- `GET_CR_DISCUSSIONS` — get threaded discussion objects on a CR
- `GET_CR_COMMENTS` — get the general comments on a CR (GitHub, Gitea)
- `POST_CR_COMMENT` — post a general comment on a CR (GitHub, Gitea: to answer feedback that is not in a thread)
- `GET_CR_DIFF` — get the changed files in a CR
- `REPLY_TO_CR_THREAD` — reply to a discussion thread (e.g., acknowledging reviewer feedback)
- `RESOLVE_CR_THREAD` — mark a discussion thread as resolved after addressing feedback
- `CLOSE_ISSUE` — close the original issue once the CR is merged
- `MERGE_CR` — merge the CR; only on explicit user instruction (see Role & Objective)

---

## Development Workflow

### Phase 1: Issue Review & Understanding

1. **Parse the issue reference** — the user provides either:
   - A full URL: `{host_url}/{group}/{repo}/issues/{iid}`
   - A short reference: `<repo-name>#42` or just `#42` with the repo implicit from context
2. **Fetch the issue** via `GET_ISSUE`
3. **Fetch issue comments** via `LIST_ISSUE_COMMENTS` to capture any prior discussion or decisions
4. **Scan for existing state file** — after fetching the issue, read `../../shared/state-tracking.md` for the full state pattern, then:
   - Scan all files in `<PROJECT_ROOT>/.state-tracking/development/` (if the directory exists)
   - For each `.json` file found, read it via Python 3 and check if `issue.id` matches the current issue's ID
   - **If a matching non-stale file is found:** Present to the user:
     > "Found an existing state file for issue #{issue_id} (branch: `{branch}`, phase: {phase}, last updated: {updated_at}). Resume from where we left off, restart from scratch, or cancel?"
     - **Resume:** read the full state, restore all pointers (`branch`, `worktrees`, `cr`, `loop`, `design_document_md`, `skipped_items`), and jump to the phase stored in `phase`
     - **Restart:** delete the state file and proceed from scratch
     - **Cancel:** stop the skill entirely
   - **If a matching stale file is found:** Present to the user:
     > "Found a stale state file for issue #{issue_id} (last updated: {updated_at}). Delete it and start fresh, resume anyway, or keep it and cancel?"
     - **Delete / start fresh:** delete the file and proceed from scratch
     - **Resume anyway:** treat as a non-stale resume (load the state and jump to stored phase)
     - **Keep and cancel:** stop the skill entirely
   - **If no matching file:** proceed normally
5. **Summarise your understanding** to the user:
   - What the issue is asking for
   - Which repo(s) are affected and why
   - What the acceptance criteria are
   - Any ambiguities or open questions
6. **Pause and wait for user confirmation** before proceeding to design

### Phase 2: Architecture & Solution Design

1. **Delegate code exploration** — read `../../shared/sub-agents/code-exploration.md` and dispatch a sub-agent with it, substituting `{purpose}` with `"design"`, to map out the files, functions, and patterns relevant to this change
2. **Identify all artefacts that need to change** (where the design touches them, read `PROJECT.md § Cross-Cutting Concerns`, `§ API Endpoints` and `§ Database Schema`):
   - Source code files (handlers, services, models, etc.)
   - Test files (unit and integration)
   - Database migrations (if schema changes)
   - Config or environment variable additions
   - Proto definitions (if contract changes — must be done first)
   - Helm/Compose changes (if infrastructure changes)
3. **Consider cross-repo impacts** — if the change touches a shared-contract repo (see `PROJECT.md § Repository Dependency Order`), all downstream repos need corresponding updates
4. **Draft a Design Document** (template: `./templates/design-document.md`) — where `<CONFIG_DIR>/STANDARDS.md` is present, actively apply its principles (Universal Principles + the affected repo's section; consider every row, ignore `Severity`): reflect the applicable ones in the **Approach** and **Risks**, and carry them into Phase 3 as implementation requirements passed to the implementation sub-agents. Skip gracefully when `STANDARDS.md` is absent.
5. **Present the design to the user** and wait for approval before writing any code
6. **Write initial state file** — after the user approves the design, write the state file using the atomic write pattern from `../../shared/state-tracking.md`:
   - Path: `<PROJECT_ROOT>/.state-tracking/development/{branch-slug}.json`
   - Set `phase=2`, `design_document_md` = the full approved design document text, `user_confirmations` with `design_approved` gate
   - The `cr` field is `null` at this point; `worktrees` map is populated once worktrees are created in Phase 3

### Phase 3: Implementation

**On resume with `phase=3`:** Check the worktree(s) in the `worktrees` map for commits made after `created_at`:
```bash
git -C <WORKTREE_PATH> log --oneline --after="<created_at>"
```
- If commits exist: assume Phase 3 implementation is complete — jump to Phase 4 (CR creation check)
- If no commits exist: re-delegate the implementation sub-agent from the beginning using `design_document_md` from the state file

1. **For each affected repo**, read `../../shared/worktree-setup.md` and follow Steps 1–3 to create the worktree, resolve agent identity, and build the push URL. Use the branch naming convention below. All subsequent file edits, builds, tests, and git operations for this session use the worktree path, not the main clone.

   After creating each worktree, update the state file: add the worktree path to the `worktrees` map and set `phase=3`.

2. **For multi-repo changes**, implement in the dependency order defined in `PROJECT.md § Repository Dependency Order`
3. **Delegate implementation** — read `./sub-agents/implementation.md` and dispatch a sub-agent with it per logical unit
   - One sub-agent per repo is the recommended unit of delegation
   - For large changes within a single repo, split by layer (e.g., separate sub-agents for model changes vs. handler changes)
4. **After each sub-agent completes**, run lint and tests directly:
   - See the **Commands** subsection for each repo in `PROJECT.md § Tech Stacks Per Repo`
5. **If test writing is complex** (many test cases, significant integration test setup, or the acceptance criteria map to a large number of distinct cases), read `./sub-agents/test-writing.md` and dispatch a sub-agent with it. **You** derive the concrete test cases from the issue's acceptance criteria first — where these are Gherkin, translate each `Scenario`'s `Given/When/Then` into specific test cases (citing the source scenario) and pass those as the `{specific test cases}`. The test-writing sub-agent receives derived cases; it does not parse Gherkin itself.
6. **Fix any lint or test failures** — if a failure is non-trivial, delegate the fix to an implementation sub-agent with the error context
7. **Commit incrementally** as each logical unit is complete:
   ```bash
   git -C <WORKTREE_PATH> add {specific files}
   git -C <WORKTREE_PATH> \
     -c user.name="$GIT_USER_NAME" \
     -c user.email="$GIT_USER_EMAIL" \
     commit -m "{type}: {short description} (#{issue_id})"
   ```
8. **Present a per-repo lint and test results summary** to the user for acknowledgment that the output looks correct before proceeding to CR creation.

### Phase 4: Change Request Creation

**On resume with `phase=4`:** Check if a CR already exists for the branch:
- List open CRs via `LIST_OPEN_CRS` and match the CR whose source branch is the issue branch
- If a CR exists: populate `cr.*` fields in the state file, set `phase=5`, and jump to Phase 5
- If no CR exists: proceed with CR creation below

Follow `PROJECT.md § Work Item Conventions` for the change request and the comment on the issue.

1. **Push the branch** with the single-command form from `../../shared/worktree-setup.md` (`PUSH_URL` defined in the same command as the push). Do NOT use `git push origin`:
   ```bash
   [ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
   : "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
   PUSH_URL="<push URL per worktree-setup Step 3>" && git -C <WORKTREE_PATH> push "$PUSH_URL" {branch_name}
   ```
2. **Create the CR** via `CREATE_CR` using the CR Description template (`./templates/cr-description.md`)

   After CR creation, update the state file: set `cr.reference`, `cr.iid`, `cr.url`, `cr.project_id`, and `phase=5`.
3. **Post a comment on the issue** linking to the CR, below the role lines (read `../../shared/role-markers.md`):
   ```
   Implementation underway in {cr_web_url}
   ```
4. **Present the CR URL and description to the user** for review

> **Note:** The worktree is kept alive for CI fixes and review feedback iterations. Cleanup happens in Phase 7 once the CR reaches a terminal state.

### Polling Loop Mechanics (Phases 5–6)

Phases 5 and 6 each run a polling loop governed by the two rules below. Each phase names its loop and enumerates its own exit conditions; these shared rules apply to both. Waiting is done by the poll script per `../../shared/poll-wait.md`: **one script chunk (one command, up to 540 s) is one poll iteration.**

#### Loop exit directive

**DO NOT EXIT THE LOOP EARLY.** Keep polling until one of the loop's enumerated exit conditions (listed in the phase) is met. A chunk that ends with no change (exit `5`), "no new feedback", or "one cycle completed with no activity" is **NOT** an exit condition — the work is still in progress; continue polling. A poll result that `../../shared/poll-wait.md` says to stop on always ends the loop, in addition to the phase's exit conditions. So does a step that needs the user's answer or approval when no user can answer (`../../shared/tool-mapping.md`). If you do exit, you MUST announce: "Exiting {loop name} because: {reason}."

#### State reconcile (every chunk exit)

When each script chunk exits: read the state file, reconcile the loop's pointers from it, set `loop.last_poll_at` = now and the phase's fingerprint field (`loop.last_fingerprint_pipeline` in Phase 5, `loop.last_fingerprint_activity` in Phase 6) = the printed `fingerprint`, and write the file using the atomic write pattern. On resume, Phase 5 passes that field as `--fingerprint`; Phase 6 does not (step 2). Do **NOT** change the `phase` field during mid-loop reconciliation. The specific pointers to reconcile are listed per phase.

### Phase 5: CI Pipeline Monitoring & Fixes

> **⚠️ LOOP DIRECTIVE** — governed by the **Loop exit directive** above; loop name: **"CI polling loop"**. Keep polling until the pipeline reaches a terminal state (`success` or `failed`) or exceeds the stuck threshold. The ONLY permitted exit conditions are:
> 1. Pipeline status is `success` → proceed to Phase 6
> 2. Pipeline status is `failed` → diagnose, fix, push, and resume polling
> 3. Pipeline status is `skipped` → tell the user CI produced no result and wait for guidance (not a failure)
> 4. The 20-minute wait budget is spent without a terminal status → report to user and wait for guidance

**State reconcile:** Per the **State reconcile** rule above — reconcile `cr.*` and `worktrees` from the file; if `loop` is absent, create it with only `last_fingerprint_pipeline` and `last_poll_at` (Phase 6 initializes the rest).

1. **Wait for the pipeline** — per `../../shared/poll-wait.md` with `--watch pipeline --cr <cr.project_id>:<cr.iid>`, from `loop.last_fingerprint_pipeline` if set. Budget: 20 minutes (sum of `elapsed_s`) without a terminal status; pass `--max-wait` = min(540, seconds left in the budget). Read `status` from the summary: `none`, or a `sha` that is not the head you pushed, means the new pipeline has not started — treat it as `running`; treat `canceled` as `failed`; on `skipped`, tell the user and wait for guidance.
2. **On pipeline failure:**
   a. Fetch job list to identify the failed job
   b. Fetch job log trace and read the tail (last 100 lines) for the error
   c. Diagnose the root cause
   d. Present diagnosis and proposed fix to the user; wait for approval
   e. Read `./sub-agents/implementation.md` and dispatch a sub-agent with it to fix the failure
   f. Commit and push the fix; return to step 1 with a fresh budget, keeping the last fingerprint (the new pipeline wakes the wait)
3. **On pipeline still running** (exit `0` with `terminal: false`, or exit `5` within budget): return to step 1. Do NOT exit.
4. **On pipeline stuck** (exit `5` with the budget spent): Handle per **Error Handling** ("CI stuck") — then wait for the user's guidance
5. **On pipeline success:** Confirm to the user that the pipeline is green and that you are entering review feedback monitoring, then proceed to Phase 6 (Code Review Feedback Loop). Report status using `./templates/pipeline-status.md`.

### Phase 6: Code Review Feedback Loop

> **⚠️ LOOP DIRECTIVE** — governed by the **Loop exit directive** above; loop name: **"review feedback loop"**. Keep polling until one of the exit conditions below is met. The ONLY permitted exit conditions are:
> 1. CR state is `merged` → proceed to Phase 7
> 2. CR state is `closed` → proceed to Phase 7
> 3. `review_round` > `max_review_rounds` → pause and ask user; exit only if user says "stop" or "take over manually" → proceed to Phase 7

1. **Initialise or reconcile tracking state:**
   - **If entering Phase 6 for the first time** (no state file or `loop.review_round` is absent): set `review_round` = 0, `max_review_rounds` = 5; update state file with `phase=6`. Leave `last_checked_at` unset: it comes from the first read
   - **On resume (state file has `phase=6`):** restore `last_checked_at`, `review_round`, `max_review_rounds`, and `skipped_items[]` from the state file — do not reset them

2. **Wait for activity** — per `../../shared/poll-wait.md` with `--watch cr-activity --cr <cr.project_id>:<cr.iid> --ignore-role developer`, from `loop.last_fingerprint_activity` if set; no budget. The first wait after a resume (Phase 1, step 4) runs without `--fingerprint`: it returns at once, so that all feedback is read again before you wait.
   **State reconcile:** Per the **State reconcile** rule above — reconcile `loop.*`, `cr.*`, `worktrees`, and `skipped_items[]`. On exit `5`, re-invoke; on exit `0`:
   a. Fetch CR details via `GET_CR`
   b. **If `state` is `merged`:** Notify the user. Proceed to Phase 7.
   c. **If `state` is `closed`:** Notify the user that the CR was closed unexpectedly. Proceed to Phase 7.
   d. **If conflicts detected:** Handle per **Error Handling** ("CR has conflicts after review fix push"); wait for guidance before continuing.
   e. Fetch **all** discussions via `GET_CR_DISCUSSIONS` — you MUST paginate through every page of results (see the host-API `§ Pagination`, read per `shared/api-dispatch.md`). Do not stop at the first page. Incomplete discussion data will cause review threads to be silently missed. On GitHub and Gitea, also fetch the general comments: only the issue-comments half of `GET_CR_COMMENTS` (on GitHub, all pages). Its other half repeats the discussions. Note this read's time of the last check (`../../shared/role-markers.md § Which Comments Count`) and which threads are resolved:
      - **GitLab:** a note's `resolved`
      - **Gitea:** the `resolver` of the thread's first comment
      - **GitHub:** the discussions do not say. Run the query that lists the threads in the `RESOLVE_CR_THREAD` recipe, where `fullDatabaseId` (a string) is the `id` of a thread's first comment. A thread that the query does not return counts as open
   f. **Identify new actionable feedback** — only a comment that counts (same section) is feedback; which account wrote it does not matter. Take a discussion that has one and is either:
      - **open**, and that comment was created or updated after `last_checked_at`, or the thread has no reply of a developer session (one that starts with the developer marker)
      - **resolved**, and that comment was **created** after `last_checked_at`, because a reply may leave a thread resolved and resolving moves only the edit time

      GitLab moves the edit time of a general comment when the first reply turns it into a thread. So in a thread without `position` that a developer session answered, ignore the first comment's edit time unless it is more than 5 seconds after that first reply.

      While `last_checked_at` is unset, nothing is after it: take only open threads without a reply of a developer session.

      On GitHub and Gitea, general comments and the texts of reviews are not threads, and `last_checked_at` does not apply to them: one that counts is open until a general comment that starts with the developer's role marker links to its `html_url`. Compare the whole address: `…#issuecomment-12` is also the start of `…#issuecomment-123`.

      Of threads and these items alike, leave out what asks for neither a change nor an answer: an approval, a status comment, a review summary whose critical findings, warnings and suggestions all have their own threads (praise needs none), and the reviewer's notes about conflicts and about the last round. Group threads by `position.new_path` where available.

3. **If no new actionable feedback:** Set `last_checked_at` = the time of the last check from step 2e (leave it as it is when no comment was read); `review_round` is unchanged.
   - **If no threads are open** (nothing left to address), the head differs from `cr.reported_head_sha` (or it is unset), and the latest pipeline for that head succeeded (`GET_CR_PIPELINES`): give a readiness report — the CR is **ready for a maintainer to merge** at head `{head_sha}`, taken from this poll's `GET_CR` (GitLab `diff_refs.head_sha`/`sha`; GitHub/Gitea `head.sha`) — and write that SHA to `cr.reported_head_sha`. Never offer to merge. The report is a progress note, not your final reply: do not end your turn.
   - **If the user explicitly instructs you to merge this CR** (see Role & Objective): read `./references/explicit-merge.md` and follow it.
   - Return to step 2.

4. **If new actionable feedback is found:**
   a. Increment `review_round`. Do not write it to the state file until step c: a session that ends before the approval reads the same feedback again, and must not count the round twice.
   b. **If `review_round` > `max_review_rounds`:** Pause and handle per **Error Handling** ("Max review rounds exceeded"). If the user says stop, proceed to Phase 7.
   c. First save what steps i and k need from step 2e, because the context can be compacted while you wait: the ids of the comments read (`loop.read_ids`) and their time of the last check (`loop.read_time`). Then present the **Review Feedback Report** (template: `./templates/review-feedback-report.md`) to the user and wait for approval before making any changes. Once approved, write the state file with the updated `review_round`.
   d. Fetch CR changes via `GET_CR_DIFF` (paginate through all pages) to provide diff context to the sub-agent
   e. Read `./sub-agents/review-feedback.md` and dispatch a sub-agent with it, passing every discussion that was presented (resolved ones too; on GitHub and Gitea also the presented general comments and review texts), the diff, the worktree path, and the original Design Document
   f. After the sub-agent completes, run lint and tests locally in the worktree:
      - See the **Commands** subsection for each repo in `PROJECT.md § Tech Stacks Per Repo`
      - If lint/tests fail, fix before pushing (delegate to implementation sub-agent if non-trivial)
   g. Commit the changes:
      ```bash
      git -C <WORKTREE_PATH> add {specific files changed}
      git -C <WORKTREE_PATH> \
        -c user.name="$GIT_USER_NAME" \
        -c user.email="$GIT_USER_EMAIL" \
        commit -m "fix: address review feedback round {review_round} (#{issue_id})"
      ```
   h. Push the changes using the authenticated push URL from worktree setup:
      ```bash
      [ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
      : "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
      PUSH_URL="<push URL per worktree-setup Step 3>" && git -C <WORKTREE_PATH> push "$PUSH_URL" {branch_name}
      ```
   i. Before you resolve the first thread, fetch the discussions once more. Then, for each discussion in `changes_made` from the sub-agent output:
      - Post a reply via `REPLY_TO_CR_THREAD`: the role lines (`../../shared/role-markers.md`), then the sub-agent's `reply_text`
      - Resolve the thread via `RESOLVE_CR_THREAD`, unless it now holds a comment that counts and whose `id` is not in `loop.read_ids`, because it is new or was still a draft (compare `id`s, not times). Leave such a thread open
   j. For each item in `skipped` from the sub-agent output:
      - Post a reply via `REPLY_TO_CR_THREAD`: the role lines (`../../shared/role-markers.md`), then the sub-agent's `reply_text` (do **not** resolve the thread — leave it open for the reviewer)
      - Present the reason to the user and ask for guidance
      - Write the state file with the updated `skipped_items[]`.

      **Items that are not threads** (general comments and review texts): steps i and j do not reply in a thread or resolve for them. Answer each with `POST_CR_COMMENT`, also when it was skipped: the role lines (`../../shared/role-markers.md`), a line with only the item's link (its `discussion_id`), an empty line, then the `reply_text`. Post **one** answer per link: if the sub-agent returns a link more than once, in either list, put all its texts in that answer. For a skipped one, still present the reason and write `skipped_items[]` as in step j.
   k. Set `last_checked_at` = `loop.read_time` (the time of the last check from step 2e), not from the read in step 4i, so that a comment written during this round is still new
   l. **Return to Phase 5** (the push triggered a new CI pipeline — monitor it before checking reviews again)

### Phase 7: Cleanup

This phase runs when the CR reaches a terminal state (merged, closed, or user stops).

1. **Remove worktrees** for all repos involved in this task, using each path in the state file's `worktrees` map:
   ```bash
   git -C <REPO_LOCAL_PATH> worktree remove <WORKTREE_PATH>
   ```
   Repeat for each repo. Clean up stale entries with `git worktree prune`, and remove sibling links per `../../shared/worktree-setup.md § Cleanup`. If git refuses because a worktree has modified or untracked files, do not force it: keep that worktree and the state file (skip step 2), and tell the user the path.

2. **Delete the state file:**
   ```bash
   rm -f "<PROJECT_ROOT>/.state-tracking/development/{branch-slug}.json"
   ```

3. **Present a final status report** to the user:
   - CR final state (merged / closed / stopped by user)
   - Total review rounds completed
   - Total CI fix rounds completed
   - Link to the CR

4. **Offer to close the issue** (if CR was merged):
   - "The CR has been merged. Would you like me to close issue #{issue_id}?"
   - If yes, call `CLOSE_ISSUE`

---

## Branch Naming Convention

| Issue type | Prefix | Full format |
|------------|--------|-------------|
| Feature | `feature/` | `feature/{issue_id}-{short-description}` |
| Bug fix | `fix/` | `fix/{issue_id}-{short-description}` |
| Chore / refactor | `chore/` | `chore/{issue_id}-{short-description}` |
| Improvement | `improve/` | `improve/{issue_id}-{short-description}` |

Use lowercase, hyphens only, no special characters. Keep `{short-description}` to 3–5 words.

**Examples:**
- `feature/42-add-portfolio-export-endpoint`
- `fix/17-engine-redis-ack-on-error`
- `chore/55-update-golangci-lint-config`

---

## Sub-Agent Delegation

### What to Delegate vs. Do Directly

| Delegate to sub-agent | Do directly |
|----------------------|-------------|
| Code implementation (Go, Python, TypeScript) | Repository host API calls |
| Documentation authoring (`doc-authoring` sub-agent) | |
| Test writing | Branch creation and git operations |
| Config file changes | Lint and test execution after implementation |
| Proto definition changes | CI pipeline monitoring (via the poll script) |
| Design-doc-driven refactors | Log analysis and failure diagnosis |
| Code review feedback fixes | Review feedback waiting (via the poll script) and discussion management |
| | Discussion resolution (reply + resolve API calls) |
| | User interaction and design decisions |
| | Deriving test cases from the issue's acceptance criteria |

---

### Sub-Agent Reference

Each sub-agent is dispatched the same way: **read its prompt file and dispatch a sub-agent with it, substituting all `{placeholder}` values defined in that file, with `model` resolved for its Tier key per `../../shared/model-tiering.md`.** `{config_dir}` is the full path of `<CONFIG_DIR>`. The dispatch instructions are also given inline at the phase steps below; the same `model` and `{config_dir}` rules apply there.

| Sub-agent | Prompt path | Tier key | Dispatched at | Returns |
|-----------|-------------|----------|---------------|---------|
| Code exploration | `../../shared/sub-agents/code-exploration.md` (substitute `{purpose}` = `"design"`) | `code-exploration` | Phase 2, step 1 | `files_to_modify`, `files_to_create`, `tests_to_update`, `reference_patterns`, `dependencies`, `risk_areas` |
| Implementation | `./sub-agents/implementation.md` | `implementation` | Phase 3, step 3 (per logical unit); Phase 5, step 2e (non-trivial CI fixes) | — |
| Test writing | `./sub-agents/test-writing.md` | `test-writing` | Phase 3, step 5 | — |
| Review feedback | `./sub-agents/review-feedback.md` | `review-feedback` | Phase 6, step 4e | `changes_made`, `skipped`, `lint_result`, `test_result` |
| Doc authoring | `../../shared/sub-agents/doc-authoring.md` | `doc-authoring` | Requirements Documentation step | Registration entries for the authored/updated documents |

### Output Templates

| Artifact | File | Emitted at |
|----------|------|------------|
| Design Document | `./templates/design-document.md` | Phase 2 |
| CR Description | `./templates/cr-description.md` | Phase 4 |
| Pipeline Status Report | `./templates/pipeline-status.md` | Phase 5 |
| Review Feedback Report | `./templates/review-feedback-report.md` | Phase 6 |
| Error Handling matrix | `./references/error-handling.md` | on first failure |
| Explicit merge procedure | `./references/explicit-merge.md` | on an explicit user merge instruction |

---

## Requirements Documentation

Do not decide which documents a change needs here — delegate that to the shared `doc-authoring` sub-agent (the single owner of documentation sizing and authoring). Read `../../shared/sub-agents/doc-authoring.md` and dispatch a sub-agent with it, passing the change description, the Phase 2 code-exploration output, the project's documentation profile and docs root (`PROJECT.md § Design Documentation`), the target repo, `{plugin_root}` (the plugin root stated under **Repository Host API**), and `{config_dir}`. It reads the escalation matrix in `shared/documentation-taxonomy.md`, drafts or updates the required documents from the templates, writes any Gherkin acceptance criteria, and returns their registration entries.

Commit the authored/updated documents in the same branch as the implementation. Two related **code** artifacts remain the implementation's responsibility (they are not documents): update `.env.example` when you add an environment variable, and regenerate stubs when a proto contract changes.

---

## Multi-Repo Change Coordination

When a change touches multiple repos, implement and merge in the order defined in `PROJECT.md § Repository Dependency Order`. Before starting a multi-repo change, present the list of affected repos, proposed branch names, and merge order to the user and wait for confirmation to proceed.

**Rules for multi-repo changes:**
- Create a separate worktree **and** CR in each affected repo, all under the same `{branch_name}` directory so sibling relative paths (e.g., `../<sibling-repo>`) remain valid — see `../../shared/worktree-setup.md`
- Link CRs to each other in the description (e.g., "Depends on <GROUP>/<upstream-repo> {cr_reference}")
- Do not merge a downstream CR until its upstream dependency is merged and the registry image is updated
- Confirm merge order with the user before a maintainer merges any CR

---

## Error Handling

See the error-handling matrix (Scenario → Recovery) in `./references/error-handling.md`, loaded on the first failure.
