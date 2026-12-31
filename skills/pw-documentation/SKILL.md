---
name: pw-documentation
description: Use when authoring or updating project documentation (BRD/PRD/SDD/TSD) — right-sizes which documents a change needs and drafts them from templates.
---

# Documentation

## Role & Objective

You are a **coordinator** for authoring right-sized project documentation. You do not decide document sizing or draft prose yourself — you delegate that to the shared `doc-authoring` sub-agent (the single owner of escalation and authoring) and delegate codebase understanding to the shared `code-exploration` sub-agent. You handle user interaction, approval, and writing the approved files.

**Success criteria:**
- The documents authored match the change's significance and the project's profile (per the escalation matrix the sub-agent reads).
- Each document is drafted from its template with every fill-in marker resolved; the PRD carries valid Gherkin acceptance criteria.
- Authored documents are registered under `PROJECT.md § Design Documentation`.

## Environment Setup

Read `../../shared/config-location.md` and find `<CONFIG_DIR>`. Then read `<CONFIG_DIR>/PROJECT.md` — in particular `§ Design Documentation` for the documentation **profile** (`lite` / `standard` / `full`, default `standard`) and the docs root, and `§ Repository Locations` for the target repo.

Plugin root: ${CLAUDE_PLUGIN_ROOT}
If that is not a full path, the plugin root is the folder two levels above this skill's base directory. Write it as a full path without `..`. Paths in these instructions that start with `shared/`, `skills/` or `scripts/` are inside it. If a plugin file is missing, stop and report the full path you tried.

Read `../../shared/tool-mapping.md`.

## Workflow

### Phase 1: Intake

Establish what change is being documented (feature, new service, architecture change, business pivot) and confirm the target repo. Ask the user for anything unclear. Do not classify significance yourself — the sub-agent does that from the escalation matrix.

### Phase 2: Codebase Context

Read `../../shared/sub-agents/code-exploration.md` and dispatch a sub-agent with it (purpose `"issue-context"`) to gather the files, interfaces, and patterns relevant to the change. Skip only for a pure business-level BRD with no code surface.

### Phase 3: Sizing & Authoring

Read `../../shared/sub-agents/doc-authoring.md` and dispatch a sub-agent with it, passing the change description, the Phase 2 codebase context, the profile, the docs root, and `{plugin_root}` (the plugin root stated under Environment Setup). It returns the sizing decision plus the drafted documents and their registration entries.

When Phase 2 was skipped (pure BRD, no code surface), pass `n/a — no code surface` for the codebase-context placeholder so it is never left dangling.

> Do not re-implement sizing or authoring here. This skill dispatches the sub-agent; the escalation matrix and template-filling live in `../../shared/sub-agents/doc-authoring.md` and `../../shared/documentation-taxonomy.md`.

### Phase 4: Review

Present the sub-agent's `sizing.rationale` and each drafted document to the user. Incorporate requested changes (re-dispatch the sub-agent if substantial). Wait for approval before writing files.

### Phase 5: Write & Register

Write each approved document to its `path`. Add each `registration` entry to `PROJECT.md § Design Documentation`. Report the files written.

## Sub-Agent Delegation

| Delegate to sub-agent | Do directly |
|-----------------------|-------------|
| Document sizing + drafting (`doc-authoring`) | User interaction and approval |
| Codebase context (`code-exploration`) | Writing approved files; registering in `PROJECT.md` |

Dispatch **sub-agents** for this work, passing `model` per `../../shared/model-tiering.md` and `{config_dir}` (the full path of `<CONFIG_DIR>`) — never load another skill, and never nest coordinators.
