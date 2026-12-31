## Worktree Setup

This directive standardizes worktree creation, agent identity, authenticated push, and cleanup across all skills and sub-agents.

### Prerequisites

Before creating a worktree, ensure:
- You have read `<CONFIG_DIR>/PROJECT.md` to obtain `<WORKTREES_BASE>` (`§ Concurrent Session Isolation`), the repo's local path, and the host configuration
- You can load the access token as the host API's `## Authentication` section describes (environment first, then `<ENV_FILE_PATH>`)

### What Sessions Share

Each session has its own worktree, but sessions still share:

- **Container ports** — only one testing session should run infrastructure at a time, or use different port mappings
- **`.env` files** outside repos — treat them as read-only
- **Issues** — two sessions must not work on the same issue at the same time; coordinate with the user before starting

### Step 1: Fetch & Create Worktree

Always fetch the latest trunk before creating a worktree:

```bash
cd <REPO_LOCAL_PATH>
git fetch origin
git worktree add \
  <WORKTREES_BASE>/.worktrees/{branch_name}/{repo_name} \
  -b {branch_name} origin/main
```

All feature branches must be based on `origin/main`. Never branch from a stale local `main` or from another feature branch.

**Sibling repositories.** Some repos reach a sibling through a relative path (a build config that names `../<SIBLING_REPO>`, or a symlink into a sibling). Worktrees under one `{branch_name}` folder are siblings, so create them there for every repo that the branch changes. Link each referenced sibling that the branch does **not** change, so that the relative path still leads to it:

```bash
ln -sfn <SIBLING_LOCAL_PATH> \
  <WORKTREES_BASE>/.worktrees/{branch_name}/<SIBLING_REPO>
```

### Step 2: Resolve Agent Identity

Resolve the agent's git identity from the repository host API. This identity is used on commit commands via `-c` flags — it is NOT persisted to any git config file.

**GitLab:**
```bash
[ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
: "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
AGENT_USER=$(curl -s -H "PRIVATE-TOKEN: $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/api/v4/user")
GIT_USER_NAME=$(printf '%s' "$AGENT_USER" | python3 -c \
  "import sys,json; u=json.load(sys.stdin); print(u['name'])")
GIT_USER_EMAIL=$(printf '%s' "$AGENT_USER" | python3 -c \
  "import sys,json; u=json.load(sys.stdin); \
print(u.get('commit_email') or u.get('email') or u['username']+'@users.noreply.<GITLAB_HOST>')")
```

**GitHub:**
```bash
[ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
: "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
AGENT_USER=$(curl -s -H "Authorization: Bearer $<API_TOKEN_ENV_VAR>" \
  "<API_BASE_URL>/user")
GIT_USER_NAME=$(printf '%s' "$AGENT_USER" | python3 -c \
  "import sys,json; u=json.load(sys.stdin); print(u['name'] or u['login'])")
GIT_USER_EMAIL=$(printf '%s' "$AGENT_USER" | python3 -c \
  "import sys,json; u=json.load(sys.stdin); \
print(u.get('email') or str(u['id'])+'+'+u['login']+'@users.noreply.<GITHUB_HOST>')")
```

**Gitea:**
```bash
[ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
: "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
AGENT_USER=$(curl -s -H "Authorization: token $<API_TOKEN_ENV_VAR>" \
  "<GITEA_HOST>/api/v1/user")
GIT_USER_NAME=$(printf '%s' "$AGENT_USER" | python3 -c \
  "import sys,json; u=json.load(sys.stdin); print(u['full_name'] or u['login'])")
GIT_USER_EMAIL=$(printf '%s' "$AGENT_USER" | python3 -c \
  "import sys,json; u=json.load(sys.stdin); \
print(u.get('email') or u['login']+'@noreply.<GITEA_HOST>')")
```

Store `GIT_USER_NAME` and `GIT_USER_EMAIL` in shell variables for the session.

### Step 3: Build Authenticated Push URL

Build a token-authenticated URL for push operations. It lives only in a shell variable — it is NOT written to any git config or remote definition — and is **defined in the same command as the push** (see Pushing below), never in an earlier command, so each push states its target.

**GitLab:**
```bash
PUSH_URL="https://oauth2:$<API_TOKEN_ENV_VAR>@<GITLAB_HOST>/<GROUP>/<REPO>.git"
```

**GitHub:**
```bash
PUSH_URL="https://oauth2:$<API_TOKEN_ENV_VAR>@<GITHUB_HOST>/<GROUP>/<REPO>.git"
```

**Gitea:**
```bash
PUSH_URL="https://oauth2:$<API_TOKEN_ENV_VAR>@<GITEA_HOST>/<GROUP>/<REPO>.git"
```

### Using Identity & Push URL

**Committing** — pass identity via `-c` flags (no persistent config):
```bash
git -C <WORKTREE_PATH> \
  -c user.name="$GIT_USER_NAME" \
  -c user.email="$GIT_USER_EMAIL" \
  commit -m "{message}"
```

**Pushing** — one command that defines the push URL (Step 3, for your host) and pushes with it (no `remote set-url`):
```bash
[ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
: "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
PUSH_URL="https://oauth2:$<API_TOKEN_ENV_VAR>@<HOST>/<GROUP>/<REPO>.git" && git -C <WORKTREE_PATH> push "$PUSH_URL" {branch_name}
```

> Do not add `-u`/`--set-upstream`: with a URL it persists the token-bearing push URL into `.git/config` in plaintext.

> **WARNING: DO NOT modify git config or remote URLs.** Never run `git config user.name`, `git config user.email`, or `git remote set-url` in any scope (global, local, or worktree). These commands persist changes that pollute the project owner's environment. Always use `-c` flags for identity and `$PUSH_URL` for authentication.

### Cleanup

When the task is complete (CR merged, closed, or user stops):

```bash
git -C <REPO_LOCAL_PATH> worktree remove \
  <WORKTREES_BASE>/.worktrees/{branch_name}/{repo_name}
git -C <REPO_LOCAL_PATH> worktree prune
```

Once the branch has no worktree left, remove each sibling link that Step 1 created, with no trailing slash, so that only the link goes:

```bash
rm <WORKTREES_BASE>/.worktrees/{branch_name}/<SIBLING_REPO>
```

### Sub-Agent Handoff

When delegating to sub-agents, pass these values:
- `<WORKTREE_PATH>` — the sub-agent's working directory
- `GIT_USER_NAME` and `GIT_USER_EMAIL` — for commits
- The push URL form (Step 3) — only if the sub-agent needs to push (most do not); it must define `PUSH_URL` in the push command itself

Sub-agents should NOT create worktrees, modify git config, or run `git fetch`. The orchestrator handles all of this.
