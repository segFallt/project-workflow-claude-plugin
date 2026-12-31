## State Tracking

This directive documents the shared state persistence pattern used by the `pw-development` and `pw-code-review` skills to survive context compaction mid-loop.

---

### Base Directory

State files live in the **project root**, also while you work in a repository or a worktree below or beside it. `<PROJECT_ROOT>` is the full path of the project root as `config-location.md` defines it: the folder in which the session was started.

```
<PROJECT_ROOT>/.state-tracking/
```

> **Important:** The worktree is cleaned up in Phase 7; the state file must outlive it until explicitly deleted.

---

### File Layout

```
.state-tracking/
  development/
    {branch-slug}.json     — one file per in-flight branch
  code-review/
    tracking.json          — single file for the pw-code-review tracking list
```

State files are gitignored (see `pw-init` skill — Step 9 adds `.state-tracking/` to `.gitignore` and creates the directory).

---

### Branch Slug Derivation

Replace every `/` with `-` in the branch name:

```
feature/42-add-portfolio-export  →  feature-42-add-portfolio-export
fix/17-redis-ack-on-error        →  fix-17-redis-ack-on-error
```

---

### State File Schema

#### Development — `.state-tracking/development/{branch-slug}.json`

```json
{
  "schema_version": 1,
  "skill": "development",
  "created_at": "2026-04-18T10:00:00Z",
  "updated_at": "2026-04-18T12:34:56Z",
  "issue": {
    "id": 42,
    "reference": "project-workflow-claude-plugin#42",
    "url": "https://gitlab.example.com/group/repo/-/issues/42",
    "title": "Add portfolio export endpoint"
  },
  "branch": "feature/42-add-portfolio-export",
  "primary_repo": {
    "name": "project-workflow-claude-plugin",
    "local_path": "/workspace/plugin/project-workflow-claude-plugin"
  },
  "worktrees": {
    "project-workflow-claude-plugin": "/workspace/worktrees/feature-42/.../project-workflow-claude-plugin"
  },
  "cr": {
    "reference": "!123",
    "iid": 123,
    "url": "https://gitlab.example.com/group/repo/-/merge_requests/123",
    "project_id": "group/repo",
    "reported_head_sha": "a4c02bd9f1e7c3b2d6a8e0f4c5b7d9e1f3a2c4b6"
  },
  "phase": 6,
  "loop": {
    "review_round": 2,
    "max_review_rounds": 5,
    "last_checked_at": "2026-04-18T12:30:00Z",
    "read_time": "2026-04-18T12:30:00Z",
    "read_ids": [1201, 1202],
    "last_poll_at": "2026-04-18T12:34:56Z",
    "last_fingerprint_pipeline": "group/repo:123=9e4c1b2a7d0f3e58",
    "last_fingerprint_activity": "group/repo:123=3f2a9c0d1e4b5a67"
  },
  "design_document_md": "## Design: #42...",
  "skipped_items": [
    {
      "discussion_id": "abc123",
      "file": "src/foo.ts",
      "line": 42,
      "reason": "Reviewer asked for a refactor that exceeds issue scope."
    }
  ],
  "user_confirmations": [
    {"gate": "design_approved", "at": "2026-04-18T10:20:00Z"}
  ]
}
```

**Field notes:**
- `cr` is `null` until the CR is created (Phase 4)
- `loop.last_checked_at` and `tracked_crs[].last_review_at` are the time of the last check (`shared/role-markers.md`): the newest creation or edit time among the comments that were read. `last_checked_at` is missing until the first read. `last_review_at` is the CR's `created_at` when there was no comment
- `loop.read_time` and `loop.read_ids` — the time of the last check and the comment ids of the `pw-development` read whose feedback is being handled, saved before the user is asked, so that they survive compaction
- `cr.reported_head_sha` (optional; absent until the first readiness report) is the CR head SHA stated in the latest Phase 6 readiness report; an explicit merge proceeds only while the CR head still equals it
- `worktrees` is a map keyed by repo name — supports multi-repo changes
- `loop.last_poll_at` is updated on every write and at each poll-script chunk exit; doubles as a liveness heartbeat
- `loop.last_fingerprint_pipeline` / `loop.last_fingerprint_activity` (optional) — the `fingerprint` the poll script last printed (`shared/poll-wait.md`) for the Phase 5 `pipeline` / Phase 6 `cr-activity` watch; passed back as `--fingerprint` so the wait continues from it after compaction. Phase 5 also passes it on resume; the first Phase 6 wait after a resume runs without it, so that all feedback is read again. Kept apart because the two kinds never match
- `design_document_md` stores the full approved design doc text (set at end of Phase 2)
- `skipped_items` is appended whenever the review-feedback sub-agent skips an item. For a general comment or review text (GitHub, Gitea), `discussion_id` is its link and `file` and `line` are `null`
- `user_confirmations` is an audit log of user-approved gates

#### Code-review — `.state-tracking/code-review/tracking.json`

```json
{
  "schema_version": 1,
  "skill": "code-review",
  "created_at": "2026-04-18T10:00:00Z",
  "updated_at": "2026-04-18T12:34:56Z",
  "tracked_crs": [
    {
      "project_id": "group/repo",
      "cr_id": 123,
      "cr_reference": "!123",
      "web_url": "https://gitlab.example.com/group/repo/-/merge_requests/123",
      "last_review_at": "2026-04-18T12:10:00Z",
      "review_round": 1,
      "skipped_items": [],
      "last_fingerprint": "group/repo:123=8b1d0e7f2c3a4d59"
    }
  ]
}
```

**Field notes:** `tracked_crs[].last_fingerprint` (optional) is that CR's `targets[...].fingerprint` entry from the poll script; Phase 2 passes all entries back, comma-joined, as `--fingerprint`. Liveness is the top-level `updated_at`.

---

### Atomic Write Pattern

Always write state files via atomic replace using `mktemp` + `mv -f`:

```bash
STATE_DIR="<PROJECT_ROOT>/.state-tracking/development"
STATE_FILE="$STATE_DIR/{branch-slug}.json"
mkdir -p "$STATE_DIR"
JSON_PAYLOAD='{ ... }'
TMP="$(mktemp "${STATE_FILE}.tmp.XXXXXX")"
printf '%s' "$JSON_PAYLOAD" > "$TMP"
mv -f "$TMP" "$STATE_FILE"
```

For `pw-code-review`, the equivalent paths are:
```bash
STATE_DIR="<PROJECT_ROOT>/.state-tracking/code-review"
STATE_FILE="$STATE_DIR/tracking.json"
# Apply the same mkdir -p / mktemp + mv -f pattern above with these paths
```

Update `updated_at` (and `loop.last_poll_at` when in a loop) on every write; in a loop that is once per poll-script chunk exit, not per minute.

---

### Python 3 Read Pattern

Always read state files via Python 3:

```bash
STATE=$(python3 -c "
import json, sys
try:
    with open('$STATE_FILE') as f:
        data = json.load(f)
    print(json.dumps(data))
except (FileNotFoundError, json.JSONDecodeError) as e:
    print('ERROR:' + str(e), file=sys.stderr)
    sys.exit(1)
")
```

Extract individual fields:

```bash
PHASE=$(printf '%s' "$STATE" | python3 -c "import sys,json; print(json.load(sys.stdin)['phase'])")
REVIEW_ROUND=$(printf '%s' "$STATE" | python3 -c "import sys,json; print(json.load(sys.stdin)['loop']['review_round'])")
CR_IID=$(printf '%s' "$STATE" | python3 -c "import sys,json; cr=json.load(sys.stdin).get('cr'); print(cr['iid'] if cr else '')")
```

---

### Stale File Detection

A state file is **stale** if either condition is true:
1. `updated_at` is more than 24 hours ago, OR
2. `cr.iid` is present AND `GET_CR` returns `state` of `merged` or `closed`

If `cr.iid` is absent (phase < 5), rely on `updated_at` alone.

---

### Corrupt File Handling

If the state file cannot be parsed (malformed JSON):
1. Warn with exactly one line: `State file for issue #N was unreadable — starting fresh.`
2. Delete the corrupt file
3. Proceed as if no state file exists

---

### Concurrency Note

Concurrent `pw-code-review` sessions against the same `tracking.json` are explicitly out of scope. The single-file design is safe for single-process usage only.
