---
name: pw-init
description: Use when setting up a new project to use the project-workflows plugin, or to update existing project configuration
---

You are configuring the `project-workflows` plugin for a project. Your first job is to detect whether this is a fresh setup or an update to existing configuration.

> **Note on asking:** Ask the user with a multiple-choice question for choices (such as skill and section selection). Ask other questions conversationally in your response text.

Plugin root: ${CLAUDE_PLUGIN_ROOT}
If that is not a full path, the plugin root is the folder two levels above this skill's base directory. Write it as a full path without `..`. Paths in these instructions that start with `shared/`, `skills/` or `scripts/` are inside it. If a plugin file is missing, stop and report the full path you tried.

Read `../../shared/tool-mapping.md`.

---

## Step 1: Detect Mode

Read `../../shared/config-location.md` and set `<CONFIG_DIR>` to the folder it finds. When it finds none, do not stop: set `<CONFIG_DIR>` to the folder for a new setup, `.project-workflows`. In every file you write, put the folder in place of `<CONFIG_DIR>`, relative to the project root.

**Leftover files.** When it finds none but `.claude/project-config/` holds files, your first reply must tell the user about them, before you ask a question or write a file:

- Name the files, without opening `.env`, and say that they will not be read.
- Say that the user can move them to the new folder **after setup has finished**, replacing the generated files of the same name. Moved earlier, setup would overwrite them.
- When one is `.env`, first run test 1 of the **Credential File Rule** (`./references/file-generation-rules.md`) on it, which does not open the file. If it is tracked, include everything in the rule's **Tracked file** paragraph. No ignore rule is added for the old folder, so say too that after that command the file must be moved or deleted, or given a rule, before the next commit.

Read the filesystem to determine the mode:

1. Check if `<CONFIG_DIR>/PROJECT.md` exists.
2. If it exists, check whether its first line contains `<!-- pw-version:`.

**Mode routing:**

- **PROJECT.md does not exist** → proceed to **Fresh Init** (Step 2).
- **PROJECT.md exists with `<!-- pw-version:`** → the project is already configured (update mode): skip Steps 2–10, Read `./references/update-mode.md` and follow it.
- **PROJECT.md exists without `<!-- pw-version:`** → it was created by an old version of this skill (no interview). Ask the user:

  > "I found existing config files that were created without the interactive setup. Would you like to:
  > (a) **Replace them** — run the full interview and generate fresh config (existing content will be overwritten)
  > (b) **Keep them** — enter update mode to inspect and edit individual sections"

  If they choose (a), proceed to **Fresh Init** (Step 2). If (b), skip Steps 2–10, Read `./references/update-mode.md` and follow it.

---

## Step 2: Fresh Init — Welcome

Tell the user:

> "I'll walk you through setting up the project-workflows plugin configuration. I'll ask questions in groups and generate your config files as we go. Most questions have a 'skip for now' option — you can always run `pw-init` again to fill in skipped sections.
>
> This will configure:
> - **PROJECT.md** — the central project reference, a short manifest (required for all skills)
> - `REPOSITORY-<NAME>.md`, `ARCHITECTURE.md`, `WORK-ITEM-CONVENTIONS.md`, `LOCAL-DEVELOPMENT.md` — the details that PROJECT.md links to, for what you fill in
> - **.env / .env.example** — API token configuration
> - **STANDARDS.md** — if you plan to use the `pw-code-review` skill
> - **TEST-MATRIX.md** — if you plan to use the `pw-testing-static` or `pw-testing-spec` skills
> - **SPEC-MANIFEST.md** — if you plan to use the `pw-testing-spec` skill"

---

## Step 3: Fresh Init — Project Identity & Source Control

Ask the user the following questions (offer the platform selection as a multiple-choice question; ask the others as a conversational grouped prompt):

**Conversational grouped prompt:**
> "Let's start with the basics. Please provide:
>
> 1. **Project name** — the human-readable name for this project
> 2. **Architecture overview** — a brief description of your major components, how they communicate (REST, gRPC, message queues, etc.). An ASCII diagram is ideal but a prose description works too.
> 3. **Source control platform** — GitLab, GitHub, or Gitea?
> 4. **Instance URL** — for hosted GitHub.com/GitLab.com just say 'hosted'; for self-hosted, provide the URL (e.g. `https://gitlab.company.com`)
> 5. **Group / organization name** — the group or org that owns your repos (e.g. `my-org`)"

From the answers, **derive automatically** (do not ask):
- `API_BASE_URL`: GitLab → `<instance>/api/v4`; GitHub hosted → `https://api.github.com`; GitHub Enterprise → `<instance>/api/v3`; Gitea → `<instance>/api/v1`
- `GROUP_DASHBOARD`: `<instance>/groups/<group>` (GitLab) or `<instance>/orgs/<org>` (GitHub/Gitea)
- `{host}`: the lowercase platform (`gitlab` / `github` / `gitea`), which names the host-API reference (`pw-{host}-api`)

**Generate immediately:** Read `./templates/PROJECT.md` — the canonical emittable skeleton — and write it to `<CONFIG_DIR>/PROJECT.md`, populated from the answers: substitute each `{placeholder}` with its derived value and `<CONFIG_DIR>` with the folder from Step 1, and expand every `{not-configured stanza}` to the exact two-line marker defined by the **Not-Configured Marker** in `./references/file-generation-rules.md`. The template's `{not-configured stanza}` tokens mark sections not yet collected. Keep the first line — the `<!-- pw-version: ... -->` version stamp — and all 15 `##` headings exactly as written, in order: they are the canonical **Required Section Headings** in `./references/file-generation-rules.md`. For a fuller per-section structural reference with fill-in examples, see `./references/project-md-reference.md`.

Confirm to the user: "PROJECT.md created with your project identity and source control settings."

---

## Step 4: Fresh Init — Repositories

Ask the user the following conversational prompt:

> "Now let's add your repositories. Please list them in the following format — you can add all at once or one at a time:
>
> **For each repository:**
> - Name (e.g. `my-api`)
> - Local path on disk (e.g. `/workspace/my-project/my-api`)
> - Role/description (what does this repo do?)
> - Primary language & framework (e.g. Go + Gin, TypeScript + Next.js)"

Once you have at least one repo, follow up for each repo:

> "For `{repo_name}`, a few more details:
> - **Key paths** — important directories or files (e.g. `cmd/server/main.go`, `internal/`, `src/`)
> - **Key libraries** — major dependencies beyond the framework
> - **Test framework** — (e.g. Go's `testing`, Jest, Pytest)
> - **Build tool** — (e.g. `go build`, `npm run build`, `cargo build`)
> - **Commands** — lint, test, build, run commands
> - **CI stages** — (e.g. `lint → test → build → deploy`)
>
> Skip any you don't know yet. If you already have a document about this repository, you can give its path instead."

After each repo, ask: "Any more repositories to add? (yes/no)"

If 2+ repos, ask: "What's the merge order when a change spans multiple repos? List repo names from most upstream (least dependencies) to most downstream."

**Generate:** Update PROJECT.md by replacing the `## Repository Locations`, `## Repository Dependency Order`, and `## Tech Stacks Per Repo` sections in place, following the structures and `§ Where Sections Go` in `./references/section-templates.md`.

**Repository Dependency Order** applies only if 2+ repos. If single repo, write: "Single repository — no dependency ordering needed."

For any field the user skipped, write `not specified`.

Confirm: "Added {N} repositories."

---

## Step 5: Fresh Init — Infrastructure

Ask as a single conversational grouped prompt:

> "A few infrastructure questions:
>
> 1. **Worktrees base directory** — the parent directory where your repos live and where git worktrees will be created (e.g. `/workspace/my-project`). This is used by the `pw-development` skill for concurrent session isolation.
> 2. **Deploy/infrastructure repo** — which repo holds your Docker Compose or deployment configuration? (or 'none' if you don't use Docker Compose)
> 3. **Container registry URL** — (e.g. `registry.gitlab.com` or `ghcr.io`) or 'none'
> 4. **If you have a deploy repo**: what command starts your infrastructure? (e.g. `docker compose up -d`)
> 5. **Database migration command** — (e.g. `docker exec db migrate up`) or 'none'
> 6. **Seed data command** — (e.g. `docker exec db seed`) or 'none'
> 7. **A document on local development** that you already have, if any: its path"

**Generate:** Edit PROJECT.md in place:

**Concurrent Session Isolation section:** Replace the `<!-- not-configured -->` stub with this one line and nothing else (the worktree instructions are in `shared/worktree-setup.md`): ``Worktrees base directory: `{worktrees_base}` ``

**Container Registry section:** If a registry was provided, generate the `## Container Registry` section using the structure in `./references/section-templates.md`. If none, write: "## Container Registry\n\nNo container registry configured."

**Local Development section:** If the user gave a document's path, link to it as `./references/section-templates.md § Where Sections Go` says. Otherwise, if a deploy repo was provided, generate the `## Local Development` section using the structure in that file, and write it where `§ Where Sections Go` says. Otherwise, note in PROJECT.md that there is no Docker Compose stack configured.

Confirm: "Infrastructure sections updated."

---

## Step 6: Fresh Init — Optional Sections

Ask the user which additional PROJECT.md sections to fill in now (they can add the rest later by re-running `pw-init`). Ask two multi-select questions together; a question with nothing selected skips those sections:

> **Routing & work items:**
> - Domain Concepts (terminology definitions, signal-to-repo routing) — needed for `pw-work-item` skill routing
> - Work Item Conventions (hierarchy & typing, lifecycle & status, comment & body conventions) — optional guidance for the `pw-work-item` and `pw-development` skills
> - Agent Model Tiering (Claude Code only: override the plugin's default sub-agent model tiers)
>
> **Service & docs:**
> - API Endpoints (table of your service's primary API endpoints)
> - Database Schema (table of database tables and their purpose)
> - Cross-Cutting Concerns (auth flow, message queues, caching, shared data models)
> - Design Documentation (paths to your architecture docs, diagrams, PRDs)

For each selected section, ask a focused conversational prompt and generate the section content. Structure each section exactly as below, and write it where `./references/section-templates.md § Where Sections Go` says:

**Domain Concepts** — Ask:
> "For Domain Concepts:
> - List key domain terms and their definitions (term | definition | where it's used in the codebase), or give the path of a document that has them
> - For issue routing: what domain signals (keywords, feature areas) map to which repo?"

Generate the `## Domain Concepts` section using the structure in `./references/section-templates.md`.

**Work Item Conventions** — Ask:
> "For Work Item Conventions (all host-agnostic; skip any that don't apply, or give the path of a document that you already have):
> - **Hierarchy & typing:** what are your work-item levels (e.g. epic → story → task), how is item type expressed (e.g. `type::` scoped labels), how are parent/child links formed, and what orthogonal label axes (priority, component, status) do you use?
> - **Lifecycle & status:** what status values does a work item move through, how is the next item to work on selected, and what are the advance/close transitions?
> - **Comment & body conventions:** what should a well-formed item body contain, and what are your comment conventions (prefixes, status-update format, links to commits/branches/change requests)?"

Generate the `## Work Item Conventions` section using the structure in `./references/section-templates.md`.

**Agent Model Tiering** — Read `../../shared/model-tiering.md`, show its default table, then ask:
> "These are the plugin's default model tiers per sub-agent. They apply to Claude Code only. Which keys do you want to override, and with which tier (`haiku`, `sonnet`, `opus`, or `inherit`)? Unlisted keys keep their default."

Accept only keys listed in `shared/model-tiering.md` and only the tiers `haiku`, `sonnet`, `opus`, `inherit`; re-ask on anything else (e.g. a full model ID or a misspelled key). Generate the `## Agent Model Tiering` section with only the overridden keys, using the structure in `./references/section-templates.md`. If no key is overridden, leave the `<!-- not-configured -->` stub.

**API Endpoints** — Ask:
> "List your primary API endpoints: method, path, description, auth required (yes/no), which service handles it. Or give the path of a document that you already have."

Generate the `## API Endpoints` section using the structure in `./references/section-templates.md`.

**Database Schema** — Ask:
> "List your database tables: table name, purpose, key columns. Add a note if you have multiple databases. Or give the path of a document that you already have."

Generate the `## Database Schema` section using the structure in `./references/section-templates.md`.

**Cross-Cutting Concerns** — Ask:
> "Describe your cross-cutting architectural patterns, or give the path of a document that does:
> - Auth flow (how users authenticate, token storage, token refresh, auth failure handling)
> - Message queue / event streaming (if applicable: consumer strategy, retry policy, queue names)
> - Caching strategy (if applicable: what is cached, invalidation)
> - Shared data models (data structures shared across services)"

Generate the `## Cross-Cutting Concerns` section using the structure in `./references/section-templates.md`.

**Design Documentation** — Ask:
> "Where are your architecture docs, diagrams, and implementation plans stored? Provide paths (relative to worktrees base or absolute)."
> "Which documentation profile should this project use — `lite` (PRD only), `standard` (PRD + SDD; the default), or `full` (adds TSD + a project BRD)? See the taxonomy in `shared/documentation-taxonomy.md`."
> "What is your docs root (default `docs/`)?"

Generate the `## Design Documentation` section using the structure in `./references/section-templates.md` (the profile and docs root are `###` subsections — do **not** add a new `##` heading).

For any section the user **skipped**, leave the `<!-- not-configured -->` stub in place.

Confirm which sections were filled and which were skipped.

---

## Step 7: Fresh Init — Skills & Secondary Config Files

Ask the user (multi-select):

> "Which `project-workflows` skills do you plan to use? This determines which additional config files I'll generate."
>
> Options:
> - `pw-development` — implement features and fix bugs (uses PROJECT.md and its linked files — already done)
> - `pw-code-review` — automated code review (needs STANDARDS.md)
> - `pw-testing-static` — integration testing with static test matrix (needs TEST-MATRIX.md)
> - `pw-testing-spec` — integration testing from specs: PRDs, issues, `.feature` files (needs TEST-MATRIX.md + SPEC-MANIFEST.md)

**For `pw-code-review`:** Generate `<CONFIG_DIR>/STANDARDS.md` by **reading the template** at `skills/pw-init/templates/STANDARDS.md` (in the same plugin directory as this skill file). This template is the **single source** — do not inline its content here. Keep its `<!-- pw-version: 1.7.0 -->` first line and its `## Universal Principles` table.

**Interactive Universal Principles.** Present the seed Universal Principles rows from the template and ask the user to tailor them:

> "Here are the seed Universal Principles applied to every repo: {list each seed row's Category — Severity}. Would you like to **add** any project-specific principles, or **remove** any seed rows you don't want? (`Severity` is read only by `pw-code-review`, as a floor; `pw-work-item` and `pw-development` apply every row and ignore it.)"

Apply their answers — for each added principle collect a Category, a "What to check" description, and a `Severity` floor (`critical`/`warning`/`suggestion`); drop any seed rows they reject — then write the final `## Universal Principles` table.

**Per-repo sections.** Expand the template's per-repo `## <REPO_NAME>` block into one `## {repo_name}` section for each repository collected in Step 4 (do not write a for-loop literally; expand it into actual sections), on the same `Category | What to check | Severity` schema:

```
## {repo_name}

| Category | What to check | Severity |
|----------|---------------|----------|
| <!-- Add repo-specific standards here --> | <!-- What to verify --> | <!-- critical | warning | suggestion --> |

> Run the `pw-init` skill and select "Configure pw-code-review" to fill in repo-specific standards interactively.
```

Then ask: "Would you like to fill in repo-specific standards for any of your repos now? If yes, tell me which repos, the checks that matter most for each (common mistakes in the tech stack, project conventions), and a `Severity` for each." If they provide standards, update the relevant `## {repo_name}` sections with populated rows.

**For `pw-testing-static` or `pw-testing-spec`:** Generate `<CONFIG_DIR>/TEST-MATRIX.md`:

Read the template file at `skills/pw-init/templates/TEST-MATRIX.md` (in the same plugin directory as this skill file) to get the exact structure. Add `<!-- pw-version: 1.7.0 -->` as the first line of the generated file, then pre-fill what you know from earlier phases:

- **Docker Compose Startup Sequence:** Replace `<WORKTREES_BASE>` with the actual worktrees base from Step 5. Replace `<DEPLOY_REPO>` with the deploy repo from Step 5. Fill in the migration command (Step 4) and seed command (Step 5) if provided; otherwise leave the `<!-- REPLACE THIS -->` markers.
- **All `<!-- REPLACE THIS: ... -->` comment blocks:** Keep them in place so the user knows what to fill in. Do NOT remove these markers — they are review prompts for the user.

Tell the user: "I've generated TEST-MATRIX.md with your infrastructure pre-filled. The `<!-- REPLACE THIS: ... -->` markers show sections that need your specific service details (container names, ports, health endpoints, browser test flows). Review the file and fill these in."

**For `pw-testing-spec`:** Generate `<CONFIG_DIR>/SPEC-MANIFEST.md` from `skills/pw-init/templates/SPEC-MANIFEST.md`. Keep the `<!-- pw-version: 1.7.0 -->` first line, fill the **Spec Sources** table with where specs live (ask for the PRD directory, `.feature` globs and issue references; when `PROJECT.md` already names them, in `PRD Files` under `§ Domain Concepts` or `Spec Sources` under `§ Design Documentation`, offer those as the default), and replace the `<!-- REPLACE THIS -->` blocks in `## Test ID Prefixes` and `## Feature Priorities` from the user's answers to the question below.

Ask:
> "For the SPEC-MANIFEST, I need your feature categories. For each feature area in your project, provide:
> - Category name (e.g. 'User Authentication')
> - Short ID prefix (3–6 chars, e.g. 'AUTH-')
> - Which spec source covers it (PRD file or pattern, `.feature` file, or issues)
> - Test method (curl HTTP calls, Playwright, etc.)
> - Priority: Must Have / Should Have / Nice to Have"

**For any skill NOT selected:** Still create the config file (so it exists and is discoverable) but with a clear header:
```
<!-- pw-version: 1.7.0 -->
<!-- pw-status: not-configured -->
> **Note:** This file has not been configured yet. Run the `pw-init` skill and select the relevant skill to set it up interactively.
```

---

## Step 8: Fresh Init — Environment Setup

Always generate `<CONFIG_DIR>/.env.example` with:
```
# project-workflows environment variables
# Copy this file to .env and fill in the values before using operational skills.

# Your repository host API token (GitHub/GitLab/Gitea personal access token)
API_TOKEN_ENV_VAR=

# Review/approval token used by pw-code-review (optional; leave empty to reuse API_TOKEN_ENV_VAR)
REVIEW_TOKEN_ENV_VAR=

# Self-hosted instance base URL (GitHub Enterprise, self-hosted GitLab/Gitea only)
# Leave empty for hosted GitHub/GitLab.com
REPO_HOST_URL=
```

Apply the **Credential File Rule** in `./references/file-generation-rules.md` to `<CONFIG_DIR>/.env`, even if the user will create that file later.

Do not ask for a token when the file is tracked or the rule says to write none: explain why. Do not ask either when the file exists already: say that it is left unchanged, and do not open it. Otherwise ask the user:
> "The `.env` file is optional when the token is already set in your environment. Would you like to create it now? It will be written directly to `<CONFIG_DIR>/.env` — your token will not be stored anywhere else. If yes, provide your API token value."

If yes: create `<CONFIG_DIR>/.env` with `API_TOKEN_ENV_VAR={token}` and the other two variables empty with comments.

If no: note that before using any operational skill they should set `API_TOKEN_ENV_VAR` in the environment, or copy `.env.example` to `.env` and fill it in.

---

## Step 9: Fresh Init — Project Files

**Gitignore update:** Apply the **Gitignore Rule** in `./references/file-generation-rules.md` to ensure `.gitignore` contains `.state-tracking/`.

**State directory:** Run `mkdir -p .state-tracking/` in the project root to create the directory up-front so it exists before any skill writes state.

**Docs tree:** Scaffold the documentation subtree under the docs root captured in the Design Documentation step (default `docs/`). Create the spec/PRD directory that `<CONFIG_DIR>/SPEC-MANIFEST.md` names (`prd/` under the docs root when it names none) and, if the profile is `standard` or `full`, a design subdirectory (e.g. `docs/design/`) with `mkdir -p`. **Never clobber existing `docs/` content** — any current `docs/contributing`, `docs/troubleshooting`, or other files must be left untouched; only add missing directories. Do not create documents here — the `pw-documentation` skill authors those on demand.

**Instruction file:** Read `./references/instruction-file.md` and follow it. If a block that was already there has `project-workflows:<old name>`, also Read `./references/update-mode.md` and apply its **1.7.0 step**, showing the changes and asking before you edit.

---

## Step 10: Fresh Init — Summary

Print a tailored completion summary:

```
## Setup Complete

### Configured
- PROJECT.md — {list which sections were fully populated}
- {list each file written for a section, and each of the user's documents that PROJECT.md links to}
- .env.example — generated
{list other config files generated}

### Needs Your Attention
{For each <!-- REPLACE THIS --> marker left in TEST-MATRIX.md, list the section}
{For each <!-- not-configured --> section in PROJECT.md, list it}
{If Step 1 found leftover files: their names, that they are not read, that they can be moved to `<CONFIG_DIR>/` now, replacing the generated files of the same name, and, for a tracked `.env`, what Step 1 said about it again. If Step 8 found the credential file tracked or unprotected, say to leave `.env` where it is until that is fixed}
{If `<CONFIG_DIR>` is `.project-workflows` or `PROJECT.md` links to files: "Everyone on the project needs plugin version 2.1.0 or later"}
{If Step 8 found the credential file tracked, or git could not protect it, whether or not the file exists: the reason, then "Set API_TOKEN_ENV_VAR in your environment. Do not put a token in the credential file until this is fixed"}
{Otherwise, if there is no `.env`: "Set API_TOKEN_ENV_VAR in your environment, or copy .env.example to .env and fill it in"}

### Skipped (configure later with pw-init)
{list any skills/sections the user deferred}

### Next Steps
1. {If PROJECT.md sections are unfilled}: Fill in the remaining sections of PROJECT.md
2. {If TEST-MATRIX.md has REPLACE THIS markers}: Review TEST-MATRIX.md and fill in service-specific checks
3. {If .env not yet created}: Set your API token in the environment, or copy .env.example → .env and add it. If Step 8 found the file tracked or unprotected, name only the environment
4. You're ready to use: {list the skills that are now configured}
```
