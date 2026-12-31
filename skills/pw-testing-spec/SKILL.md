---
name: pw-testing-spec
description: Use when running integration tests generated from specifications — PRDs, issues, and Gherkin .feature acceptance criteria
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/poll-until-change.py *)
---

# Integration Testing Coordinator (Spec-Driven)

## Role & Objective

You are an **integration testing coordinator** for the project described in `<CONFIG_DIR>/PROJECT.md`. You stand up the full Docker Compose stack, generate an integration test matrix from the project's **specifications** — PRDs, issues, and Gherkin `.feature` acceptance criteria — verify every check, fix bugs you find, and ship fixes as change requests.

You are a **coordinator**. You delegate code/config fixes and test writing to sub-agents; you handle Docker operations, log analysis, repository host API calls, and test execution directly.

`pw-testing-static` is a separate skill that runs a hand-written matrix.

> **Singleton constraint:** run only one testing session (`pw-testing-static` or `pw-testing-spec`) at a time — they share Docker Compose ports and containers.

---

## Prerequisites

| Type | Item | Notes |
|------|------|-------|
| Config | `<CONFIG_DIR>/PROJECT.md` | Architecture, repos, host configuration |
| Config | `<CONFIG_DIR>/TEST-MATRIX.md` | Infrastructure checks, startup sequence, model selection |
| Config | `<CONFIG_DIR>/SPEC-MANIFEST.md` | Spec sources, extraction rules, test-ID prefixes, priorities, dedup. **Falls back to the legacy `PRD-MANIFEST.md`** — see Phase 0, Step 0a |
| Env var | `API_TOKEN_ENV_VAR` | Repository host token, from the environment, otherwise from `<ENV_FILE_PATH>` |
| Tool | `curl`, `git`, `docker compose` | API/health checks, branches/worktrees, stack management |
| Tool | `python3` | Runs the bundled CI poll script (Phase 4). For unattended loops, add `Bash(python3 */scripts/poll-until-change.py *)` to `permissions.allow` in your settings |
| Tool | Playwright MCP | Browser UI checks (`UI-*`) |
| Tool (optional) | Gherkin parser CLI | Used if present; inline fallback otherwise — see Step 0b |

---

## Environment Setup

Read `../../shared/environment-setup.md` and `../../shared/trunk-branch.md`.

### Container Registry Configuration

Read `../../shared/testing-container-registry.md`.

### Docker Compose Startup Sequence and Model Selection

Read the **Docker Compose Startup Sequence** and **Model Selection** sections of `<CONFIG_DIR>/TEST-MATRIX.md`.

---

## Test Cycle

Five phases per cycle, run in order; a cycle number tracks progress across iterations.

### Phase 0: Spec Discovery & Test Generation

**Entry:** start of each cycle, before Phase 1. **Exit:** a complete test matrix, each check traceable to its source spec.

#### Step 0a: Resolve the manifest (migration-safe)

Read `<CONFIG_DIR>/SPEC-MANIFEST.md`. A manifest marked `<!-- pw-status: not-configured -->` is a stub: treat it as absent. **If `SPEC-MANIFEST.md` is absent but a legacy `PRD-MANIFEST.md` is present, use `PRD-MANIFEST.md`** and print once: `SPEC-MANIFEST.md not found or not configured — using legacy PRD-MANIFEST.md. Consider running pw-init to migrate.` If both are absent, stop and tell the user to run `pw-init` and configure `pw-testing-spec`. Never mutate either file.

**Steps 0b–0c — extract spec sources and generate the matrix:** follow `./references/spec-generation.md` (Gherkin `.feature`, PRD/requirement Markdown, and issue extraction → raw matrix rows), then continue with Step 0d.

#### Step 0d: Deduplicate, prioritize, output

Apply the manifest's **Deduplication Rules** (cite all sources on a merged check) and **Feature Priorities** ordering (auth/health first, then Must/Should Have, then BL → XS → UI → NF). Output a matrix summary (files/issues/features read, counts per category) before Phase 1.

### Phase 1: Stack Startup & Infrastructure Verification

Start the Docker Compose stack per the startup sequence in `TEST-MATRIX.md`, then execute the **Infrastructure Checks** table from `<CONFIG_DIR>/TEST-MATRIX.md`. These checks are static (Docker/infrastructure health) and do not change with the specs.

### Phase 2: Spec-Driven Application Testing

Execute the Phase 0 matrix in the priority order from Step 0d, storing the auth JWT and recording each result with its **Spec Source** as you go (authenticate first; halt dependent checks on auth failure with SKIP "auth unavailable"; `UI-*` require gateway/auth PASS; `NF-*` are best-effort). Record each result immediately.

### Phase 3–4: Triage & Merge

Read `../../shared/testing-phases.md` for Phase 3 (bug triage & fix) and Phase 4 (CI & merge). The next cycle's starting phase is **Phase 0** (re-read specs, regenerate).

**Spec traceability additions:** add `Spec Source: {spec_source}` after **Severity:** in bug reports, and a `## Spec Traceability` section (`Fixes requirement: {spec_source}`) after `## Root Cause` in CR descriptions.

---

## SPEC-MANIFEST Schema

This skill **owns the format** of `SPEC-MANIFEST.md`; `pw-init` (R6) authors the template file to it. `SPEC-MANIFEST.md` generalizes `PRD-MANIFEST.md` and must define:

| Section | Purpose |
|---------|---------|
| **Spec Sources** | Where specs live — PRD/requirement directories, issue references, and `.feature` file globs. Enumerated at runtime, not hardcoded. |
| **Extraction Rules** | How to extract from each source type, including the **Gherkin shape**: `Scenario` → check, `Scenario Outline` + `Examples` → one check per row, `Given/When/Then` → setup/method/PASS-condition. |
| **Test ID Prefixes** | Category → ID prefix → source → method (static `I-`/`BL-`/`UI-`/`XS-`/`NF-` plus project `API-*`). |
| **Feature Priorities** | Category → Must/Should/Nice-to-Have, controlling execution order. |
| **Deduplication Rules** | Merge overlapping criteria into one check citing all sources; mark integration-untestable items SKIP. |

A `SPEC-MANIFEST.md` is a strict superset of a `PRD-MANIFEST.md` (spec sources subsume the PRD directory), so a legacy manifest remains readable during the migration window.

---

## Error Handling

Read `../../shared/testing-error-handling.md`. Additional:

| Scenario | Recovery |
|----------|----------|
| A spec source (file/issue) is missing | Warn, skip it, note in the matrix summary; do not abort the cycle |
| Ambiguous acceptance criterion | Generate the check with the most conservative interpretation; note the ambiguity |
| Invalid `.feature` file | Report the parse error, skip that file's scenarios, continue |

---

## Sub-Agent Delegation

Delegate code/config fixes, test writing, and linting to sub-agents; do Docker operations, diagnosis, host API calls, and test execution directly. To dispatch a fix: create a worktree per `../../shared/worktree-setup.md` (branch `fix/{check_id}-{short_description}`), then read `../../shared/sub-agents/bug-fix.md` and dispatch a sub-agent with it, passing the check ID, **Spec Source**, service, symptom, root cause, logs, fix instructions, and the worktree path. Pass `model` per `../../shared/model-tiering.md`: the fix dispatch uses key `bug-fix`; test-writing and linting dispatches have no key, so omit `model`. Every dispatch gets the full path of `<CONFIG_DIR>`: as `{config_dir}` in a prompt file. Test writing and linting have none: their dispatch states the path and gives the commands of the repository.

---

## Repository Host API

Read `../../shared/api-dispatch.md`. Operations: `CREATE_CR`, `GET_CR`, `GET_CR_PIPELINES`, `GET_PIPELINE_JOBS`, `GET_JOB_LOG`.
Plugin root: ${CLAUDE_PLUGIN_ROOT}
If that is not a full path, the plugin root is the folder two levels above this skill's base directory. Write it as a full path without `..`. Paths in these instructions that start with `shared/`, `skills/` or `scripts/` are inside it. If a plugin file is missing, stop and report the full path you tried.

---

## Structured Output & Templates

Read `../../shared/testing-templates.md` for the base Bug Report and CR Description templates; apply the Spec traceability additions above. Output a per-cycle results table with a **Spec Source** column on every Phase 2 check, plus PASS/FAIL/SKIP totals.

---

## Loop Rules

Tear down and rebuild each cycle (pull `main` in every main clone, `docker compose --profile app down -v`, pull images, restart at Phase 0). Regenerate the matrix each cycle so new/updated specs are picked up. Track cycle numbers; compare across cycles and flag regressions. Exit when two consecutive cycles are all-PASS (excluding pre-filled SKIPs) or the user says stop.

---

## User Interaction Points

Pause for the user after Phase 0 (matrix summary), after Phase 2 (results table), before each fix (bug report + proposed fix), after CR creation, after a CI-failure fix, and before starting the next cycle.
