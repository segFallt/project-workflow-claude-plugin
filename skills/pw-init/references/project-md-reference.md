# <PROJECT_NAME> — Project Reference

> **Note:** This is an extended, human-readable reference for the expected `PROJECT.md` section structure, placeholder conventions, and per-section fill-in examples. The canonical **emittable** skeleton that `pw-init` reads and writes is `../templates/PROJECT.md`; this companion file is loaded on demand for richer guidance and is not itself emitted.

> **Purpose:** This file provides the AI coding agent with the information needed to navigate, understand, and modify the project codebase. It is the central configuration that all action prompts reference at runtime via `PROJECT.md § Section Name` patterns. Fill in every section before using the action prompts.

The table at the top says which file to read when (rows: `section-templates.md § Where Sections Go`):

```
| File | Read when |
|------|-----------|
| [REPOSITORY-API.md](REPOSITORY-API.md) | A task touches `api` |
| [ARCHITECTURE.md](ARCHITECTURE.md) | A task changes how components work together, an endpoint or a table, or a term is unclear |
| [WORK-ITEM-CONVENTIONS.md](WORK-ITEM-CONVENTIONS.md) | A task creates, changes or comments on a work item, or creates a change request |
| [LOCAL-DEVELOPMENT.md](LOCAL-DEVELOPMENT.md) | A task starts the project, or runs its services or tests locally |
| [STANDARDS.md](STANDARDS.md) | A task designs, writes or reviews a change |
| [TEST-MATRIX.md](TEST-MATRIX.md) | A task runs or changes integration tests |
| [SPEC-MANIFEST.md](SPEC-MANIFEST.md) | A task makes tests from specifications |
```

---

## Overview

> [FILL IN] Replace this section with your system architecture overview. Include a text/ASCII diagram showing major components, how they communicate (REST, gRPC, message queues, etc.), and which repositories own which components.

```
<COMPONENT_1> (repo-name-1)
      |  <PROTOCOL>
      v
<COMPONENT_2> (repo-name-2)
      |
      +-- <DEPENDENCY_A>
      +-- <DEPENDENCY_B>
      +-- <DEPENDENCY_C>
```

---

## Source Control

> [FILL IN] Configure your repository hosting platform, credentials, and API access. All action prompts read this section for API interaction patterns.

| Setting | Value |
|---------|-------|
| Platform | `<REPO_HOST>` |
| Instance | `<INSTANCE_URL>` |
| Group / Organization | `<GROUP>` |
| Group dashboard | `<INSTANCE_URL>/groups/<GROUP>` |
| API base | `<API_BASE_URL>` |

### Credential Loading

Credentials come from the environment first, otherwise from `<ENV_FILE_PATH>` (optional when they are set in the environment):

```
<API_TOKEN_ENV_VAR>=<personal access token>
<REVIEW_TOKEN_ENV_VAR>=<review bot token — used only by code review prompts>
```

> **Review token:** The code review prompt uses `<REVIEW_TOKEN_ENV_VAR>` instead of the general token. See the review prompt's Environment Setup for its loading instructions.

Once configured, action skills read the `pw-<host>-api` reference section-by-section per the plugin's `shared/api-dispatch.md`, where `<host>` is the lowercase selected `<REPO_HOST>`. **The `project-workflows` plugin ships a host-API reference for each supported host (`pw-gitlab-api`, `pw-github-api`, `pw-gitea-api`), also invocable directly.** Do not edit them; they document the standardized operation names used by the action prompts.

---

## Repository Locations

> [FILL IN] List every repository in the project with its local path, role, and primary tech stack.

| Repo Name | Local Path | Role / Description | Primary Tech Stack |
|-----------|------------|--------------------|--------------------|
| | | | |
| | | | |
| | | | |

---

## Repository Dependency Order

> [FILL IN] When a change touches multiple repos, implement and merge in this order. List repos from most upstream (fewest dependencies) to most downstream.

| Build Order | Repo | Role in Dependency Chain | Notes |
|-------------|------|--------------------------|-------|
| | | | |
| | | | |
| | | | |

---

## Container Registry

> [FILL IN] Configure your container registry URL, image naming convention, and login command.

| Setting | Value |
|---------|-------|
| Registry URL | `<REGISTRY_URL>` |

### Image Naming Convention

```
<REGISTRY_URL>/<GROUP>/<REPO_NAME>:<TAG>
```

### Registry Login

```bash
docker login <REGISTRY_URL> -u <username> -p $<API_TOKEN_ENV_VAR>
```

---

## Tech Stacks Per Repo

> [FILL IN] Document the tech stack for each repository. Repeat the block below for each repo in your project.

When the details are in files, the section holds only the links:

```
## Tech Stacks Per Repo

- [`api`](REPOSITORY-API.md)
```

### `<REPO_NAME>`

**Purpose:** _Brief description of what this repo does._

| Property | Value |
|----------|-------|
| Language | |
| Language version | |
| Framework | |
| Key libraries | |
| Test framework | |
| Build tool | |

#### Key Paths

```
<list key files and directories here>
```

#### Commands

| Action | Command |
|--------|---------|
| Lint | |
| Test | |
| Build | |
| Run | |

#### CI Stages

```
<stage-1> -> <stage-2> -> <stage-3> -> <stage-4>
```

> **Note:** Repeat this block for each repository.

---

## Cross-Cutting Concerns

> [FILL IN] Document architectural patterns shared across repos here. Common examples are listed below as a starting framework — remove, add, or modify sections as appropriate for your project.

### Authentication Flow

1. _Describe how users authenticate (e.g., JWT, OAuth, API key)_
2. _Describe token storage and injection_
3. _Describe token refresh / expiry handling_
4. _Describe how auth failures are handled_

### Message Queue / Event Streaming Patterns

_If your system uses message queues (Redis Streams, RabbitMQ, Kafka, etc.), describe:_

- Consumer strategy (at-least-once, exactly-once, etc.)
- Retry and dead-letter-queue (DLQ) policy
- Consumer group naming conventions
- Stream/topic/queue names

### Caching Strategy

_Describe any caching layers (Redis, in-memory, CDN) and invalidation patterns._

### Shared Data Models

_List data structures or contracts shared across services (e.g., protobuf definitions, shared TypeScript types, JSON schemas)._

---

## Domain Concepts

> [FILL IN] Define domain terminology, and map domain signals to repositories.

### Terminology

| Term | Definition | Where Used |
|------|------------|------------|
| | | |
| | | |
| | | |

### Domain Signals to Repo Mapping

_Use these signals to route issues and changes to the correct repository:_

| Domain Signals | Repo |
|----------------|------|
| | |
| | |
| | |

---

## Work Item Conventions

> [FILL IN] Host-agnostic conventions for how this project structures, types, and manages work items (issues, epics, tasks). Consumed as optional guidance by the `pw-work-item` skill; leave a subsection unconfigured if it does not apply.

### Hierarchy & Typing

> [FILL IN] Define your work-item levels (e.g. epic → story → task), how item type is expressed (e.g. `type::` scoped labels), how parent/child links are formed, and any orthogonal label axes (priority, component, status) used alongside type.

| Level | Type Label | Parent Link | Notes |
|-------|------------|-------------|-------|
| | | | |
| | | | |

**Orthogonal label axes:** _List label namespaces used alongside type (e.g. `priority::`, `component::`) and their allowed values._

### Lifecycle & Status

> [FILL IN] Define the status values a work item moves through, how the next item to work on is selected, and the transitions for advancing and closing an item.

| Status | Meaning | Advance To | Set When |
|--------|---------|------------|----------|
| | | | |
| | | | |

**Selection:** _Describe how the next work item is chosen (e.g. highest-priority open item assigned to the current user)._

### Comment & Body Conventions

> [FILL IN] Define conventions for work-item bodies and comments.

- _Body structure: what sections a well-formed item body contains._
- _Comment conventions: prefixes, status-update format, when to comment._
- _Cross-references: how to link commits, branches, and change requests._

---

## Agent Model Tiering

> [FILL IN] Applies to Claude Code only. Optional per-project overrides of the plugin's default sub-agent model tiers (`shared/model-tiering.md` in the plugin). List only the keys you override; unlisted keys keep their default. Values: `haiku`, `sonnet`, `opus`, or `inherit` (the session model).

| Sub-agent | Tier |
|-----------|------|
| code-exploration | sonnet |

---

## API Endpoints

> [FILL IN] List the primary API endpoints exposed by your services.

| Method | Path | Description | Auth Required | Service |
|--------|------|-------------|---------------|---------|
| | | | | |
| | | | | |
| | | | | |

---

## Database Schema

> [FILL IN] List the database tables and their purposes. Add a separate table section per database if you have more than one.

| Table | Description | Key Columns |
|-------|-------------|-------------|
| | | |
| | | |
| | | |

---

## Concurrent Session Isolation

> [FILL IN] The base directory for git worktrees and repo clones. The worktree instructions are in the plugin's `shared/worktree-setup.md`.

Worktrees base directory: `<WORKTREES_BASE>`

---

## Local Development

> [FILL IN] Document the startup order and per-service run commands for local development.

### Starting Infrastructure

```bash
cd <WORKTREES_BASE>/<DEPLOY_REPO>
cp .env.example .env      # fill in secrets
# <INFRASTRUCTURE_START_COMMAND>
```

### Running Services Individually

```bash
# Service 1
cd <WORKTREES_BASE>/<SERVICE_1_REPO>
# <SERVICE_1_RUN_COMMAND>

# Service 2
cd <WORKTREES_BASE>/<SERVICE_2_REPO>
# <SERVICE_2_RUN_COMMAND>

# Service 3
cd <WORKTREES_BASE>/<SERVICE_3_REPO>
# <SERVICE_3_RUN_COMMAND>
```

---

## Design Documentation

> [FILL IN] Point to architecture docs, PRDs, diagrams, and design plans.

| Document | Path |
|----------|------|
| System overview | `<WORKTREES_BASE>/<DOCS_REPO>/` |
| Architecture docs | `<WORKTREES_BASE>/<DOCS_REPO>/docs/architecture/` |
| Diagrams | `<WORKTREES_BASE>/<DOCS_REPO>/docs/architecture/diagrams/` |
| Implementation plans | |

### Documentation Profile

`standard` — one of `lite` / `standard` / `full` (default `standard`). Sets which documents this project maintains (see `shared/documentation-taxonomy.md`).

### Docs Root

`docs/`

---

## Appendix: Placeholder Reference

> Summary of all `<PLACEHOLDER>` tokens defined in this file. Fill in every placeholder before using the action prompts.

| Placeholder | Description | Example |
|-------------|-------------|---------|
| `<PROJECT_NAME>` | Human-readable project name | My Platform |
| `<INSTANCE_URL>` | Repository host instance URL | `https://gitlab.company.com` or `https://github.com` |
| `<GROUP>` | Group or organization name | `my-org` |
| `<API_BASE_URL>` | API base URL for the repo host | `https://gitlab.company.com/api/v4` or `https://api.github.com` |
| `<REPO_HOST>` | Repository hosting platform | `GitLab` \| `GitHub` \| `Gitea` |
| `<API_TOKEN_ENV_VAR>` | Env var name holding the general API token | `MY_PROJECT_GITLAB_TOKEN` |
| `<REVIEW_TOKEN_ENV_VAR>` | Env var name holding the review bot token | `MY_PROJECT_REVIEW_TOKEN` |
| `<CONFIG_DIR>` | Configuration folder, relative to the project root | Set by `pw-init` |
| `<ENV_FILE_PATH>` | Path to `.env` file | `<CONFIG_DIR>/.env` |
| `<WORKTREES_BASE>` | Base directory for git worktrees and repo clones | `/workspace/my-project` |
| `<REGISTRY_URL>` | Container registry URL | `registry.gitlab.com` |
| `<REPO_NAME>` | Name of a repository (used in templates) | `my-service` |
| `<DOCS_REPO>` | Name of the documentation repository | `my-docs` |
| `<DEPLOY_REPO>` | Name of the deployment/infrastructure repository | `my-deploy` |
| `<COMPONENT_1>`, `<COMPONENT_2>` | Architecture diagram component names | `API Gateway`, `Backend Service` |
| `<PROTOCOL>` | Communication protocol between components | `REST`, `gRPC`, `WebSocket` |
| `<SERVICE_N_REPO>`, `<SERVICE_N_RUN_COMMAND>` | Repo name and run command for each service (N = 1, 2, 3, …) | `my-api`, `go run ./cmd/server` |
