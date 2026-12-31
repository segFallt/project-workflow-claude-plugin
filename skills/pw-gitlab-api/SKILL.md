---
name: pw-gitlab-api
description: Use when making GitLab REST API calls — provides curl patterns for MRs, issues, notes, and branch operations
---

# GitLab REST API Reference

This document maps standardized operation names to their GitLab REST API equivalents. Action prompts reference these operations by name (e.g., `CREATE_CR`, `POST_CR_COMMENT`) instead of embedding inline curl examples.

---

## Authentication

Token header: `PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>`

The environment comes first; the credential file `<ENV_FILE_PATH>` is optional. Start every command that uses the token with these two lines (variables do not carry over between commands):
```bash
[ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
: "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
```
`<ENV_FILE_PATH>` must contain a `/`: write a bare file name such as `.env` as `./.env` (`sh` and `zsh` do not look for a bare name in the current folder). If the second line fails, stop before any change and tell the user which variable to set and which file was checked. Never print the token.

curl base:
```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/..."
```

For POST/PUT requests, add `-H "Content-Type: application/json"` and `-d '{...}'`.

> The token variable name depends on the calling skill. `pw-code-review` agents use
> `REVIEW_TOKEN_ENV_VAR`; all other agents use `API_TOKEN_ENV_VAR`. Substitute
> the correct variable wherever `<API_TOKEN_ENV_VAR>` appears in the examples below.

---

## Terminology Mapping

| Generic Term | GitLab Term |
|---|---|
| Change Request (CR) | Merge Request (MR) |
| CR ID | MR IID (`iid`, not `id`) |
| CR reference | `!{iid}` |
| Comment | Note |
| Comment thread | Discussion |
| CI Pipeline | Pipeline |
| Check / Job | Job |
| Approve CR | Approve MR |
| Repository | Project |
| Base branch | Target branch (`target_branch`) |
| Head branch | Source branch (`source_branch`) |
| Issue reference | `#{iid}` |

---

## Project/Repo Identification

GitLab identifies projects by **URL-encoded path** or **numeric project ID**.

- A project at `<GROUP>/my-service` is referenced as `<GROUP>%2Fmy-service` in API URLs.
- Use `<GROUP>%2F{repo_name}` in API paths throughout this document.
- Numeric project IDs (from `project_id` in responses) can also be used interchangeably in place of the encoded path.

Example:
```
# Using URL-encoded path
GET <API_BASE_URL>/api/v4/projects/<GROUP>%2Fmy-service/merge_requests

# Using numeric project ID
GET <API_BASE_URL>/api/v4/projects/42/merge_requests
```

---

## Pagination

GitLab paginates list endpoints. Always paginate when the result set may exceed one page.

**Parameters:** `per_page` (max 100), `page` (1-based, default 1).

**Pattern — loop until empty page:**
```bash
PAGE=1
ALL_RESULTS="[]"
while true; do
  RESPONSE=$(curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
    "{endpoint_url}?per_page=100&page=${PAGE}{&other_params}")
  COUNT=$(printf '%s' "$RESPONSE" | jq 'arrays | length')
  [ -n "$COUNT" ] || { echo "Page ${PAGE} is not a list: ${RESPONSE}" >&2; ALL_RESULTS=""; break; }
  # Exit when page is empty
  [ "$COUNT" -eq 0 ] && break
  ALL_RESULTS=$(printf '%s\n%s' "$ALL_RESULTS" "$RESPONSE" | jq -s '.[0] + .[1]')
  [ "$COUNT" -lt 100 ] && break
  PAGE=$((PAGE + 1))
done
```

An empty `ALL_RESULTS` means that the read failed; `[]` means that there are no entries.

> **When to paginate:** Always paginate `GET_CR_DISCUSSIONS`, `GET_CR_COMMENTS`, `GET_CR_DIFF`, `LIST_OPEN_CRS`, and `LIST_ISSUE_COMMENTS`. Any endpoint returning an array may be paginated.

---

## API Operations

### 1. LIST_OPEN_CRS

List all open merge requests for the group.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/groups/<GROUP>/merge_requests?state=opened&per_page=100"
```

**Key response fields:** `iid`, `project_id`, `title`, `author`, `source_branch`, `target_branch`, `draft`, `updated_at`, `web_url`, `has_conflicts`, `changes_count`.

---

### 2. GET_CR

Get merge request details, including `diff_refs`.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}"
```

**Key response fields:** `iid`, `title`, `description`, `state` (`opened`, `closed`, `merged`), `source_branch`, `target_branch`, `has_conflicts`, `detailed_merge_status`, `diff_refs` (`base_sha`, `head_sha`, `start_sha`), `merge_user`, `merged_at`, `updated_at`, `web_url`.

> **`detailed_merge_status` values:** `mergeable`, `unchecked`, `checking`, `conflict`, `not_open`, `not_approved`, `draft_status`, `discussions_not_resolved`, `ci_must_pass`, `ci_still_running`, `need_rebase`, `requested_changes`, `merge_request_blocked`, `preparing`, `commits_status`, `approvals_syncing`, `jira_association_missing`, `merge_time`, `status_checks_must_pass`, `security_policy_violations`, `locked_paths`, `locked_lfs_files`, `title_regex`.

> **Deprecated fields still present:** `merge_status` (deprecated since 15.6 — use `detailed_merge_status`); `merged_by` (deprecated since 14.7 — use `merge_user`).

---

### 3. GET_CR_DIFF

Get MR diff (paginated list of changed files).

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/diffs?per_page=100"
```

**Key response fields:** Paginated array of diff objects. Each has `old_path`, `new_path`, `a_mode`, `b_mode`, `diff` (unified diff string), `new_file`, `renamed_file`, `deleted_file`, `generated_file`, `collapsed` (diff excluded but fetchable), `too_large` (diff excluded and not retrievable).

> **Note:** The previous `/changes` endpoint was deprecated in GitLab 15.7 and is scheduled for removal in API v5. The `/diffs` endpoint returns a bare array of file diff objects (not the MR object with an embedded `changes` array). Paginate with `page` and `per_page` parameters.

> **⚠️ Pagination required:** This endpoint returns at most 100 items per page. Paginate through all pages (see Pagination section above) when MRs have many changed files.

---

### 4. CREATE_CR

Create a new merge request.

```bash
curl -s -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{
    "source_branch": "{feature_branch}",
    "target_branch": "main",
    "title": "{MR title}",
    "description": "{MR description}",
    "remove_source_branch": true
  }' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests"
```

**Key response fields:** `iid`, `web_url`, `state`, `source_branch`, `target_branch`.

---

### 5. APPROVE_CR

Approve a merge request.

```bash
curl -s -w '\n%{http_code}' -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/approve"
```

**Key response fields:** `approved`, `approved_by`. The last line is the HTTP status (`000`: no answer).

A refusal is normally `401` with the message `401 Unauthorized` and no reason, or `403` when the account may not approve at all. An approval that this account has already given is answered with `401` too. So before you report a refusal or a missing approval (the answer to an approval that worked can get lost), read `user_has_approved`; if it is `true`, the MR is approved:

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/approvals"
```

---

### 6. UNAPPROVE_CR

Remove approval from a merge request. The call affects only the approval of the token's own account.

```bash
curl -s -w '\n%{http_code}' -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/unapprove"
```

**Key response fields:** `approved`, `approved_by`, `approvals_required`, `approvals_left`. The last line is the HTTP status (`000`: no answer).

Status `404` means that nothing was withdrawn, because this account had not approved or the MR is merged or being merged: that is not an error. With any other status outside 2xx, the approval may still stand.

---

### 7. MERGE_CR

Merge a merge request.

```bash
curl -s -X PUT \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{
    "sha": "{head_sha}",
    "should_remove_source_branch": true,
    "squash": false
  }' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/merge"
```

**Optional request parameters:** `sha` (must match source branch HEAD — ensures only reviewed commits merge), `should_remove_source_branch`, `squash`, `squash_commit_message`, `merge_commit_message`, `auto_merge` (merge when pipeline succeeds).

> **Note:** `merge_when_pipeline_succeeds` was deprecated in GitLab 17.11 — use `auto_merge` instead.

**Key response fields:** `state` (should become `merged`), `merge_user`, `merged_at`, `web_url`.

---

### 8. POST_CR_COMMENT

Post a general comment (note) on a merge request.

```bash
curl -s -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{"body": "{comment text}"}' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/notes"
```

**Key response fields:** `id`, `body`, `author`, `created_at`.

---

### 9. POST_CR_INLINE_COMMENT

Post an inline discussion thread on a specific line in the diff.

```bash
curl -s -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{
    "body": "{comment text}",
    "position": {
      "position_type": "text",
      "base_sha": "{diff_refs.base_sha}",
      "head_sha": "{diff_refs.head_sha}",
      "start_sha": "{diff_refs.start_sha}",
      "old_path": "{file path before change}",
      "new_path": "{file path after change}",
      "new_line": {line_number_in_new_file}
    }
  }' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/discussions"
```

See the **Inline Comment Position Object** section below for full details on the `position` field.

**Key response fields:** `id` (discussion ID), `notes[0].id`, `notes[0].body`, `notes[0].position`.

---

### 10. RESOLVE_CR_THREAD

Resolve a discussion thread.

```bash
curl -s -X PUT \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{"resolved": true}' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/discussions/{discussion_id}"
```

**Key response fields:** `id`, `notes[].resolved`.

---

### 11. GET_CR_COMMENTS

List all notes (comments) on a merge request.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/notes?per_page=100"
```

**Key response fields:** Array of note objects with `id`, `body`, `author`, `created_at`, `updated_at`, `system` (boolean, true for system-generated notes).

> **⚠️ Pagination required:** This endpoint returns at most 100 items per page. You MUST paginate through all pages (see Pagination section above) to get all comments.

---

### 12. GET_CR_LINKED_ISSUES

Get issues that will be closed when the MR is merged.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/closes_issues"
```

**Key response fields:** Array of issue objects with `iid`, `title`, `description`, `labels`, `web_url`.

---

### 13. GET_CR_PIPELINES

Get pipeline status for a merge request.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/pipelines"
```

**Key response fields:** Array of pipeline objects with `id`, `status` (`running`, `pending`, `success`, `failed`, `canceled`), `web_url`.

---

### 14. GET_PIPELINE_JOBS

List all jobs in a pipeline.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/pipelines/{pipeline_id}/jobs"
```

**Key response fields:** Array of job objects with `id`, `name`, `stage`, `status`, `duration`, `web_url`.

---

### 15. GET_JOB_LOG

Get raw log output for a job.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/jobs/{job_id}/trace"
```

**Response:** Raw plain text of the job log. Read the tail for error messages in failed jobs.

---

### 16. GET_ISSUE

Get issue details.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues/{issue_iid}"
```

**Key response fields:** `iid`, `title`, `description`, `labels`, `milestone`, `state`, `assignees`, `issue_type` (e.g., `issue`, `incident`, `test_case`, `task`), `type` (uppercase enum, e.g., `ISSUE`), `web_url`.

> **Deprecated fields still present:** `assignee` (singular, deprecated — use `assignees` array); `epic_iid` (top-level, deprecated for API v5 — use `epic.iid` instead).

---

### 17. CREATE_ISSUE

Create a new issue.

```bash
curl -s -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "{issue title}",
    "description": "{issue description}",
    "labels": "{comma-separated label names}",
    "milestone_id": {milestone_id},
    "issue_type": "issue"
  }' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues"
```

**Optional request parameters:** `labels`, `milestone_id`, `issue_type` (one of `issue`, `incident`, `test_case`, `task` — default: `issue`), `assignee_ids`, `due_date`, `confidential`.

**Key response fields:** `iid`, `web_url`, `title`, `labels`, `milestone`, `issue_type`, `type`.

---

### 18. CLOSE_ISSUE

Close an issue.

```bash
curl -s -X PUT \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{"state_event": "close"}' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues/{issue_iid}"
```

**Key response fields:** `iid`, `state` (should become `closed`), `web_url`.

---

### 19. LIST_LABELS

List available labels for a project.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/labels"
```

**Key response fields:** Array of label objects with `name`, `color`, `description`.

---

### 20. LIST_GROUP_LABELS

List group-level labels that apply across all repos in the group.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/groups/<GROUP>/labels"
```

**Key response fields:** Array of label objects with `name`, `color`, `description`.

---

### 21. LIST_MILESTONES

List active milestones for a project.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/milestones?state=active"
```

**Key response fields:** Array of milestone objects with `id`, `iid`, `title`, `due_date`.

---

### 22. SEARCH_BRANCHES

Search for branches matching a query.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/repository/branches?search={query}"
```

**Key response fields:** Array of branch objects with `name`, `commit.id`, `commit.message`, `merged`, `protected`.

---

### 23. POST_ISSUE_COMMENT

Post a comment (note) on an issue.

```bash
curl -s -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{"body": "{comment text}"}' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues/{issue_iid}/notes"
```

**Key response fields:** `id`, `body`, `author`, `created_at`.

---

### 24. REPLY_TO_CR_THREAD

Reply to an existing discussion thread on a merge request.

```bash
curl -s -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{"body": "{reply text}"}' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/discussions/{discussion_id}/notes"
```

**Key response fields:** `id`, `body`, `author`, `created_at`.

---

### 25. GET_CR_DISCUSSIONS

List all threaded discussions on a merge request.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/discussions?per_page=100"
```

**Key response fields:** Array of discussion objects. Each has `id`, `notes[]` (array of note objects with `id`, `body`, `author`, `created_at`, `updated_at`, `resolvable`, `resolved`, `position`). The `position` field is present for inline comment threads and contains `new_path` and `new_line`.

> **⚠️ Pagination required:** This endpoint returns at most 100 items per page. You MUST paginate through all pages (see Pagination section above) to ensure no discussions are missed. Failing to paginate will silently drop review threads.

---

### 26. SEARCH_ISSUES

Search for issues by keyword.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues?state=opened&search={query}"
```

Search with 2-3 keywords from the issue title. Returns open issues with matching content.

**Key response fields:** Array of issue objects with `iid`, `title`, `description`, `labels`, `state`, `web_url`.

---

### 27. UPDATE_ISSUE

Update an issue's description and labels (does not close it — see `CLOSE_ISSUE`).

```bash
curl -s -X PUT \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "{updated issue description}",
    "labels": "{comma-separated label names}"
  }' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues/{issue_iid}"
```

**Optional request parameters:** `labels` (comma-separated string — **replaces all** labels on the issue), `add_labels` / `remove_labels` (comma-separated — add or remove labels incrementally without replacing the full set), `description`.

**Key response fields:** `iid`, `description`, `labels`, `updated_at`, `web_url`.

---

### 28. LIST_ISSUES

List issues filtered by state and labels (label/state filtering — for keyword search use `SEARCH_ISSUES`).

**Group-scoped (all repos in the group):**
```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/groups/<GROUP>/issues?labels={labels}&state=opened&per_page=100"
```

**Project-scoped (single repo):**
```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues?labels={labels}&state=opened&per_page=100"
```

**Optional request parameters:** `labels` (comma-separated label names — matches issues carrying all listed labels), `state` (`opened`, `closed`, or `all`), `milestone`, `search`.

**Key response fields:** Array of issue objects with `iid`, `title`, `description`, `labels`, `state`, `web_url`.

> **⚠️ Pagination required:** This endpoint returns at most 100 items per page. Paginate through all pages (see Pagination section above) when filtering large issue sets.

---

### 29. LIST_ISSUE_COMMENTS

List all notes (comments) on an issue.

```bash
curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/issues/{issue_iid}/notes?sort=asc&per_page=100"
```

**Key response fields:** Array of note objects with `id`, `body`, `author`, `created_at`, `updated_at`, `system` (boolean, true for system-generated notes — filter these out to keep only human comments).

> **⚠️ Pagination required:** This endpoint returns at most 100 items per page. You MUST paginate through all pages (see Pagination section above) to get all comments.

---

## Inline Comment Position Object

The `position` object is required when posting inline comments via `POST_CR_INLINE_COMMENT`. It tells GitLab exactly which line of which file to attach the comment to.

### Obtaining `diff_refs`

First, call `GET_CR` to retrieve the merge request details. The response includes a `diff_refs` object:

```json
{
  "diff_refs": {
    "base_sha": "abc123...",
    "head_sha": "def456...",
    "start_sha": "ghi789..."
  }
}
```

### Position Object Structure

```json
{
  "position_type": "text",
  "base_sha": "<from diff_refs.base_sha>",
  "head_sha": "<from diff_refs.head_sha>",
  "start_sha": "<from diff_refs.start_sha>",
  "old_path": "<file path before change>",
  "new_path": "<file path after change>",
  "new_line": "<line number in new version of file>",
  "old_line": "<line number in old version of file>"
}
```

### Line Targeting Rules

| Change Type | Set `new_line` | Set `old_line` | Notes |
|---|---|---|---|
| Added line | Yes | No | Line exists only in the new version |
| Removed line | No | Yes | Line exists only in the old version |
| Unchanged (context) line | Yes | Yes | Line exists in both versions |

### Complete Example

```bash
curl -s -X POST \
  -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  -H "Content-Type: application/json" \
  -d '{
    "body": "This variable should be declared as `const` since it is never reassigned.",
    "position": {
      "position_type": "text",
      "base_sha": "abc123def456abc123def456abc123def456abcd",
      "head_sha": "def456abc123def456abc123def456abc123defg",
      "start_sha": "789abc123def456abc123def456abc123def456ab",
      "old_path": "src/handler.js",
      "new_path": "src/handler.js",
      "new_line": 42
    }
  }' \
  "<API_BASE_URL>/api/v4/projects/<GROUP>%2F{repo_name}/merge_requests/{mr_iid}/discussions"
```

---

## Field Reference

| Field | Type | Description |
|---|---|---|
| `iid` | integer | Project-scoped issue/MR number (use this in API paths, not `id`) |
| `id` | integer | Global unique ID across the entire GitLab instance (rarely needed in API paths) |
| `project_id` | integer | Numeric project ID; can substitute for URL-encoded path in API URLs |
| `web_url` | string | Full URL to view the MR/issue in a browser |
| `source_branch` | string | Head branch name (the branch being merged) |
| `target_branch` | string | Base branch name (the branch being merged into) |
| `diff_refs` | object | Contains `base_sha`, `head_sha`, `start_sha` for positioning inline comments |
| `has_conflicts` | boolean | Whether the MR has merge conflicts with the target branch |
| `draft` | boolean | Whether the MR is marked as a draft |
| `state` | string | Current state: `opened`, `closed`, or `merged` (MRs); `opened` or `closed` (issues) |
| `detailed_merge_status` | string | Granular merge readiness — see `GET_CR` for full value list |
| `merge_status` | string | **Deprecated since 15.6** — use `detailed_merge_status` instead |
| `changes_count` | string | Number of changed files in the MR (returned as a string) |
| `author` | object | User object with `id`, `username`, `name`, `avatar_url` |
| `merge_user` | object | User who merged the MR (replaces deprecated `merged_by`) |
| `merged_by` | object | **Deprecated since 14.7** — use `merge_user` instead |
| `merged_at` | string | ISO 8601 timestamp of when the MR was merged |
| `labels` | array | Array of label strings applied to the issue/MR |
| `milestone` | object | Milestone object with `id`, `iid`, `title`, `due_date` |
| `updated_at` | string | ISO 8601 timestamp of the last update |
| `created_at` | string | ISO 8601 timestamp of creation |
| `description` | string | Body text of the MR or issue (Markdown) |
| `issue_type` | string | Issue work item type (lowercase): `issue`, `incident`, `test_case`, `task` |
| `type` | string | Issue work item type (uppercase enum): e.g., `ISSUE`, `TASK`, `INCIDENT` |
| `assignees` | array | Array of user objects assigned to the issue (use this, not `assignee`) |
| `assignee` | object | **Deprecated** — use `assignees` array instead |
| `epic` | object | Epic linked to the issue; use `epic.iid` (not the deprecated top-level `epic_iid`) |
| `resolved` | boolean | Whether a discussion thread or note is resolved |
| `resolvable` | boolean | Whether a note can be resolved |
| `system` | boolean | Whether a note was auto-generated by GitLab (e.g., status changes) |
| `position` | object | For inline notes: contains `new_path`, `new_line`, `old_path`, `old_line`, `position_type` |
