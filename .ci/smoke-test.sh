#!/bin/sh
# smoke-test.sh — Verify structural integrity of skills and shared sub-agents.
#
# Checks:
#   1. Each skills/<name>/SKILL.md exists and is non-empty.
#   2. Each skills/<name>/sub-agents/*.md is non-empty.
#   3. Each shared/sub-agents/*.md is non-empty.
#   4. On-demand pointers in SKILL.md files (./sub-agents/, ./templates/,
#      ./references/, ../../shared/, ../../scripts/*.py,
#      ${CLAUDE_PLUGIN_ROOT}/scripts/*.py) and scripts/*.py pointers in
#      shared/*.md resolve to existing, non-empty files. {plugin_root}/ paths in
#      sub-agent prompts resolve too (a trailing / names a folder).
#   5. skills/pw-init/templates/STANDARDS.md has its required heading and columns.
#   6. Each host-API skill (gitlab/github/gitea) has the section and operation
#      anchors shared/api-dispatch.md extracts.
#   7. Bundled Python scripts compile and their unit tests pass (needs python3).
#   8. skills/ and shared/ name actions, not one agent tool's features (except
#      shared/tool-mapping.md and shared/model-tiering.md).
#   9. Shipped files do not name the internal GitLab host.
#  10. skills/ and shared/ name no configuration folder (except
#      shared/config-location.md and skills/pw-init/).
#  11. skills/ and shared/ do not pipe a variable from echo into python3 or jq.
#
# Exits 1 if any check fails, 0 if all pass.

set -eu

# ── Resolve repo root (parent of this script's directory) ────────────────────

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)

FAILED=0

# FAILED is used as an accumulator rather than failing immediately on the first
# error. This lets the script report all problems at once so the user can fix
# them in a single pass instead of discovering failures one at a time.
#
# NOTE for contributors: because errors are accumulated rather than propagated,
# commands inside $(...) subshells or after || operators are NOT covered by
# set -eu. If a check can fail silently, call fail() explicitly instead of
# relying on errexit to catch it.

pass() {
  printf '[PASS] %s\n' "$1"
}

fail() {
  printf '[FAIL] %s\n' "$1"
  FAILED=1
}

# ── 1. Each skills/<name>/SKILL.md exists and is non-empty ───────────────────

for skill_dir in "$REPO_ROOT/skills"/*/; do
  # Skip if glob matched nothing or a non-directory
  [ -d "$skill_dir" ] || continue

  skill_name=$(basename "$skill_dir")
  skill_md="$skill_dir/SKILL.md"

  if [ -f "$skill_md" ] && [ -s "$skill_md" ]; then
    pass "skills/$skill_name/SKILL.md exists and is non-empty"
  elif [ ! -f "$skill_md" ]; then
    fail "skills/$skill_name/SKILL.md does not exist"
  else
    fail "skills/$skill_name/SKILL.md is empty"
  fi
done

# ── 2. Each skills/<name>/sub-agents/*.md is non-empty ───────────────────────

for agent_file in "$REPO_ROOT/skills"/*/sub-agents/*.md; do
  [ -f "$agent_file" ] || continue

  rel=$(echo "$agent_file" | sed "s|$REPO_ROOT/||")

  if [ -s "$agent_file" ]; then
    pass "$rel is non-empty"
  else
    fail "$rel is empty"
  fi
done

# ── 3. Each shared/sub-agents/*.md is non-empty ──────────────────────────────

for agent_file in "$REPO_ROOT/shared/sub-agents"/*.md; do
  [ -f "$agent_file" ] || continue

  rel=$(echo "$agent_file" | sed "s|$REPO_ROOT/||")

  if [ -s "$agent_file" ]; then
    pass "$rel is non-empty"
  else
    fail "$rel is empty"
  fi
done

# ── 4. On-demand pointers in SKILL.md files resolve ──────────────────────────
#
# Progressive-disclosure skills defer detail to Layer-3 files loaded on demand.
# Resolve the pointer forms the skills use so a dangling relocation link fails
# CI:
#   ./sub-agents/<...>.md   ./templates/<...>.md   ./references/<...>.md
#     — resolved relative to the skill's own directory
#   ../../shared/<...>.md   — cross-skill modules at the repo root (this also
#     non-empty-checks shared/sub-agents/ pointers, in addition to check 3)
#   ../../scripts/<...>.py, ${CLAUDE_PLUGIN_ROOT}/scripts/<...>.py — bundled
#     scripts (the latter is the form used in `allowed-tools` frontmatter)
# shared/*.md files name scripts as `<PLUGIN_ROOT>/scripts/<...>.py`; any
# `scripts/<...>.py` in them must exist under the repo root.
# Sub-agent prompts name plugin files as {plugin_root}/<path>, which the
# dispatching skill fills in; a path ending in / must be a folder.
# Each file target must exist and be non-empty. Cross-skill ../<skill>/SKILL.md
# redirects are intentionally out of scope (not Layer-3 relocation pointers).

for skill_md in "$REPO_ROOT/skills"/*/SKILL.md; do
  [ -f "$skill_md" ] || continue

  skill_dir=$(dirname "$skill_md")
  skill_name=$(basename "$skill_dir")

  # Match the four relocation-pointer forms; dedupe so a file referenced
  # several times is only reported once. Paths use no spaces, so word-splitting
  # the result in the loop below is safe.
  refs=$(grep -oE '(\.\./\.\./shared/[A-Za-z0-9_/.-]+\.md|\./(sub-agents|templates|references)/[A-Za-z0-9_/.-]+\.md|\.\./\.\./scripts/[A-Za-z0-9_/.-]+\.py|\$\{CLAUDE_PLUGIN_ROOT\}/scripts/[A-Za-z0-9_/.-]+\.py)' "$skill_md" | sort -u || true)

  for ref in $refs; do
    # Resolve relative to the SKILL.md's directory; the filesystem collapses
    # the ../.. segments during the -f/-s lookup. ${CLAUDE_PLUGIN_ROOT} is the
    # repo root.
    case "$ref" in
      '${CLAUDE_PLUGIN_ROOT}/'*) target="$REPO_ROOT/${ref#*\}/}" ;;
      *) target="$skill_dir/$ref" ;;
    esac

    if [ -f "$target" ] && [ -s "$target" ]; then
      pass "skills/$skill_name/SKILL.md -> $ref resolves"
    elif [ ! -f "$target" ]; then
      fail "skills/$skill_name/SKILL.md -> $ref does not exist"
    else
      fail "skills/$skill_name/SKILL.md -> $ref is empty"
    fi
  done
done

for shared_md in "$REPO_ROOT/shared"/*.md; do
  [ -f "$shared_md" ] || continue

  shared_name=$(basename "$shared_md")
  refs=$(grep -oE 'scripts/[A-Za-z0-9_/.-]+\.py' "$shared_md" | sort -u || true)

  for ref in $refs; do
    target="$REPO_ROOT/$ref"

    if [ -f "$target" ] && [ -s "$target" ]; then
      pass "shared/$shared_name -> $ref resolves"
    elif [ ! -f "$target" ]; then
      fail "shared/$shared_name -> $ref does not exist"
    else
      fail "shared/$shared_name -> $ref is empty"
    fi
  done
done

for agent_file in "$REPO_ROOT/shared/sub-agents"/*.md "$REPO_ROOT/skills"/*/sub-agents/*.md; do
  [ -f "$agent_file" ] || continue

  rel=$(echo "$agent_file" | sed "s|$REPO_ROOT/||")
  refs=$(grep -oE '\{plugin_root\}/[A-Za-z0-9_/.-]+' "$agent_file" | sort -u || true)

  for ref in $refs; do
    target="$REPO_ROOT/${ref#*\}/}"

    # -f is false for a path ending in /, and -d is only tried for one.
    if { [ -f "$target" ] && [ -s "$target" ]; } || { [ "${ref%/}" != "$ref" ] && [ -d "$target" ]; }; then
      pass "$rel -> $ref resolves"
    else
      fail "$rel -> $ref is missing or empty"
    fi
  done
done

# ── 5. STANDARDS.md template carries its required headings/columns ───────────
#
# .ci/smoke-test.sh's directory globs (checks 1-4) do not reach
# skills/pw-init/templates/*, so a renamed or malformed STANDARDS.md template would
# otherwise slip through CI. This check guards the template pw-init reads as its
# single source: the `## Universal Principles` heading and the normalized
# `Category | What to check | Severity` column header must both be present.

standards_tmpl="$REPO_ROOT/skills/pw-init/templates/STANDARDS.md"

if [ ! -f "$standards_tmpl" ]; then
  fail "skills/pw-init/templates/STANDARDS.md does not exist"
elif ! grep -q '^## Universal Principles' "$standards_tmpl"; then
  fail "skills/pw-init/templates/STANDARDS.md missing '## Universal Principles' heading"
elif ! grep -q '^| Category | What to check | Severity |' "$standards_tmpl"; then
  fail "skills/pw-init/templates/STANDARDS.md missing 'Category | What to check | Severity' column header"
else
  pass "skills/pw-init/templates/STANDARDS.md has required headings and columns"
fi

# ── 6. Host-API skills carry the anchors shared/api-dispatch.md extracts ─────
#
# shared/api-dispatch.md reads host-API sections by heading with awk instead of
# loading the whole skill, so a renamed or missing heading would silently drop
# a recipe. Each host skill must contain every top-level section the read set
# names and exactly one `### N. NAME` heading per operation (N is ignored).

API_SECTIONS='Authentication|Project/Repo Identification|Pagination|Inline Comment Position Object|Field Reference'
API_OPERATIONS='LIST_OPEN_CRS GET_CR GET_CR_DIFF CREATE_CR APPROVE_CR UNAPPROVE_CR
MERGE_CR POST_CR_COMMENT POST_CR_INLINE_COMMENT RESOLVE_CR_THREAD GET_CR_COMMENTS
GET_CR_LINKED_ISSUES GET_CR_PIPELINES GET_PIPELINE_JOBS GET_JOB_LOG GET_ISSUE
CREATE_ISSUE CLOSE_ISSUE LIST_LABELS LIST_GROUP_LABELS LIST_MILESTONES
SEARCH_BRANCHES POST_ISSUE_COMMENT REPLY_TO_CR_THREAD GET_CR_DISCUSSIONS
SEARCH_ISSUES UPDATE_ISSUE LIST_ISSUES LIST_ISSUE_COMMENTS'

for host in gitlab github gitea; do
  api_md="$REPO_ROOT/skills/pw-$host-api/SKILL.md"
  rel="skills/pw-$host-api/SKILL.md"

  if [ ! -f "$api_md" ]; then
    fail "$rel does not exist (required by shared/api-dispatch.md)"
    continue
  fi

  host_ok=1

  # Section names contain spaces, so split on '|' rather than whitespace.
  old_ifs=$IFS
  IFS='|'
  for section in $API_SECTIONS; do
    if ! grep -qxF "## $section" "$api_md"; then
      fail "$rel ($host) missing section '## $section'"
      host_ok=0
    fi
  done
  IFS=$old_ifs

  for op in $API_OPERATIONS; do
    count=$(grep -cE "^### [0-9]+\. $op[[:space:]]*\$" "$api_md" || true)
    if [ "$count" -ne 1 ]; then
      fail "$rel ($host) has $count '### N. $op' headings (expected exactly 1)"
      host_ok=0
    fi
  done

  if [ "$host_ok" -eq 1 ]; then
    pass "$rel has all api-dispatch section and operation anchors"
  fi
done

# ── 7. Bundled Python scripts compile and pass their unit tests ─────────────
#
# Skills run scripts/*.py with the user's python3 (stdlib only). Compile them
# with the builtin compile() — `python3 -m py_compile` always writes a .pyc,
# even with PYTHONDONTWRITEBYTECODE=1 — then run the stdlib unittest suite
# (recorded fixtures, no network).

if ! command -v python3 >/dev/null 2>&1; then
  fail "python3 not found; cannot check scripts/*.py"
else
  for py in "$REPO_ROOT/scripts"/*.py; do
    [ -f "$py" ] || continue
    rel=$(echo "$py" | sed "s|$REPO_ROOT/||")
    if python3 -c 'import sys; compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec")' "$py"; then
      pass "$rel compiles"
    else
      fail "$rel does not compile"
    fi
  done

  if [ -d "$REPO_ROOT/scripts/tests" ]; then
    if (cd "$REPO_ROOT" && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts/tests); then
      pass "scripts/tests unit tests pass"
    else
      fail "scripts/tests unit tests failed"
    fi
  fi
fi

# ── 8. Skills and shared modules name actions, not one tool's features ───────
#
# Tool names belong in shared/tool-mapping.md (and shared/model-tiering.md, which
# is Claude Code only), so the workflows run the same way on every agent tool.

# Backticked names count too; /loop only as a command, not inside a path.
TOOL_NAMES='`?(Agent|Skill|Edit|Bash)`?[ -]tool|`?Bash`? call|AskUserQuestion|run_in_background|(^|[^A-Za-z0-9_./-])/loop([^A-Za-z0-9_-]|$)|CLAUDE_CODE_'

hits=$(cd "$REPO_ROOT" && grep -rnE "$TOOL_NAMES" skills shared | grep -vE '^shared/(tool-mapping|model-tiering)\.md:' || true)

if [ -z "$hits" ]; then
  pass "skills/ and shared/ name no tool-specific features"
else
  fail "tool-specific names outside shared/tool-mapping.md (describe the action instead):"
  printf '%s\n' "$hits"
fi

# ── 9. Shipped files do not name the internal GitLab host ────────────────────
#
# Users get these files from GitHub and cannot reach the internal host. The list
# matches the release archive in .gitlab-ci.yml.

rc=0
hits=$(cd "$REPO_ROOT" && grep -rnF 'gitlab.n3.pingleberry.com' skills shared scripts .claude-plugin README.md CHANGELOG.md) || rc=$?

if [ "$rc" -eq 1 ]; then
  pass "shipped files do not name the internal GitLab host"
elif [ "$rc" -gt 1 ]; then
  fail "could not search the shipped files for the internal GitLab host (grep exit $rc)"
else
  fail "internal GitLab host in shipped files (link to GitHub instead):"
  printf '%s\n' "$hits"
fi

# ── 10. Only the lookup module and pw-init name a configuration folder ───────
#
# Everything else writes <CONFIG_DIR> or {config_dir}, so a project can use
# either folder.

rc=0
hits=$(cd "$REPO_ROOT" && grep -rnF -e '.claude/project-config' -e '.project-workflows' skills shared) || rc=$?
hits=$(printf '%s\n' "$hits" | grep -vE '^(shared/config-location\.md|skills/pw-init/[^:]*):' || true)

if [ "$rc" -gt 1 ]; then
  fail "could not search skills/ and shared/ for configuration folders (grep exit $rc)"
elif [ -z "$hits" ]; then
  pass "skills/ and shared/ name no configuration folder"
else
  fail "fixed configuration folder (write <CONFIG_DIR>, see shared/config-location.md):"
  printf '%s\n' "$hits"
fi

# ── 11. JSON is not passed on with echo ──────────────────────────────────────
#
# echo in zsh and dash turns the \n inside a JSON string into a real line break,
# which the JSON reader rejects. printf '%s' passes the text on unchanged.

rc=0
hits=$(cd "$REPO_ROOT" && grep -rnE 'echo +(-[a-zA-Z]+ +)?"?\$\{?[A-Za-z_][A-Za-z0-9_]*\}?"? *\| *(python3|jq)' skills shared) || rc=$?

if [ "$rc" -eq 1 ]; then
  pass "skills/ and shared/ pass no variable from echo into python3 or jq"
elif [ "$rc" -gt 1 ]; then
  fail "could not search skills/ and shared/ for echo pipes (grep exit $rc)"
else
  fail "variable passed on with echo (use printf '%s'):"
  printf '%s\n' "$hits"
fi

# ── Summary ───────────────────────────────────────────────────────────────────

if [ "$FAILED" -eq 0 ]; then
  printf '\nAll checks passed.\n'
  exit 0
else
  printf '\nOne or more checks failed.\n'
  exit 1
fi
