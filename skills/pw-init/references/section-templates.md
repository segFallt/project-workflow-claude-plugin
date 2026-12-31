## Where Sections Go

These sections go to a file in `<CONFIG_DIR>`. All others stay in `PROJECT.md`.

| Section | File | Read when |
|---------|------|-----------|
| Tech Stacks Per Repo | `REPOSITORY-<NAME>.md`, one for each repository | A task touches `{repo_name}` |
| Cross-Cutting Concerns | `ARCHITECTURE.md` | A task changes how components work together |
| API Endpoints | `ARCHITECTURE.md` | A task changes an endpoint |
| Database Schema | `ARCHITECTURE.md` | A task changes a table |
| Domain Concepts › Terminology | `ARCHITECTURE.md` | A term is unclear |
| Work Item Conventions | `WORK-ITEM-CONVENTIONS.md` | A task creates, changes or comments on a work item, or creates a change request |
| Local Development | `LOCAL-DEVELOPMENT.md` | A task starts the project, or runs its services or tests locally |

- Names are in capitals, also the repository's: `trading-engine` gets `REPOSITORY-TRADING-ENGINE.md`.
- A file starts with the heading of its first section (for Terminology, `## Domain Concepts`), with no version stamp above it. Later sections are added to it.
- In `PROJECT.md`, the section keeps its heading, with only the link below it. Tech Stacks Per Repo has a list with one link for each repository. Of Domain Concepts, only `### Terminology` becomes a link:

  ```
  ## API Endpoints

  [ARCHITECTURE.md](ARCHITECTURE.md)
  ```

  ```
  ## Tech Stacks Per Repo

  - [`api`](REPOSITORY-API.md)
  ```
- **Table:** each linked file, also the user's own document, has one row in the table at the top of `PROJECT.md`, above the `STANDARDS.md` row. Its "Read when" names only the subjects of the sections that the file holds, in one sentence: with all four sections of `ARCHITECTURE.md`, "A task changes how components work together, an endpoint or a table, or a term is unclear". The documents in the Design Documentation table get no row.
- **The user's own document:** when the answer is the path of a document, link to it, write no file and leave the document unchanged. A relative path from the user starts at the project root; in the link, it starts at `<CONFIG_DIR>`. When the path does not exist, say so and ask again.
- Never overwrite a file that `PROJECT.md` does not link to, and never add a section to a document that the user named: ask for another file name.
- A section that is skipped keeps the not-configured marker in `PROJECT.md`, and one that does not apply says so there. Neither gets a file.

## Repository Locations

```
## Repository Locations

| Repo Name | Local Path | Role / Description | Primary Tech Stack |
|-----------|------------|--------------------|--------------------|
| {repo_1} | {path_1} | {role_1} | {stack_1} |
...
```

## Repository Dependency Order

```
## Repository Dependency Order

| Build Order | Repo | Role in Dependency Chain | Notes |
|-------------|------|--------------------------|-------|
| 1 | {most_upstream_repo} | {role} | |
...
```

## Tech Stacks Per Repo

```
## Tech Stacks Per Repo

### `{repo_name}`

**Purpose:** {brief description}

| Property | Value |
|----------|-------|
| Language | {language} |
| Language version | {version or "not specified"} |
| Framework | {framework} |
| Key libraries | {comma-separated} |
| Test framework | {test_framework} |
| Build tool | {build_tool} |

#### Key Paths

```
{key paths, one per line}
```

#### Commands

| Action | Command |
|--------|---------|
| Lint | {lint_cmd} |
| Test | {test_cmd} |
| Build | {build_cmd} |
| Run | {run_cmd} |

#### CI Stages

```
{stage_1} → {stage_2} → ...
```
```

## Container Registry

```
## Container Registry

| Setting | Value |
|---------|-------|
| Registry URL | `{registry_url}` |

### Image Naming Convention

```
{registry_url}/{group}/{repo_name}:{tag}
```

### Registry Login

```bash
docker login {registry_url} -u {username} -p $API_TOKEN_ENV_VAR
```
```

## Local Development

```
## Local Development

### Starting Infrastructure

```bash
cd {worktrees_base}/{deploy_repo}
cp .env.example .env      # fill in secrets
{infrastructure_start_command}
```

### Running Services Individually

```bash
{one block per repo from Phase 4, using the run command they provided}
```
```

## Domain Concepts

```
## Domain Concepts

### Terminology

| Term | Definition | Where Used |
|------|------------|------------|
{rows from user input}

### Domain Signals to Repo Mapping

| Domain Signals | Repo |
|----------------|------|
{rows from user input}
```

## Work Item Conventions

```
## Work Item Conventions

### Hierarchy & Typing

{levels, type labels, parent/child links, and orthogonal label axes from user input — or "Not applicable."}

### Lifecycle & Status

{status values, selection rule, and advance/close transitions from user input — or "Not applicable."}

### Comment & Body Conventions

{body structure, comment conventions, and cross-reference conventions from user input — or "Not applicable."}
```

## Agent Model Tiering

```
## Agent Model Tiering

> Applies to Claude Code only.

| Sub-agent | Tier |
|-----------|------|
{one row per overridden key from user input: `| {key} | {tier} |`}
```

## API Endpoints

```
## API Endpoints

| Method | Path | Description | Auth Required | Service |
|--------|------|-------------|---------------|---------|
{rows from user input}
```

## Database Schema

```
## Database Schema

| Table | Description | Key Columns |
|-------|-------------|-------------|
{rows from user input}
```

## Cross-Cutting Concerns

```
## Cross-Cutting Concerns

### Authentication Flow

{description from user}

### Message Queue / Event Streaming Patterns

{description from user, or "Not applicable."}

### Caching Strategy

{description from user, or "Not applicable."}

### Shared Data Models

{description from user, or "Not applicable."}
```

## Design Documentation

```
## Design Documentation

| Document | Path |
|----------|------|
{rows from user input}

### Documentation Profile

`{lite | standard | full}` — default `standard`. Sets which documents this project maintains (see `shared/documentation-taxonomy.md`).

### Docs Root

`{docs_root, default docs/}`
```
