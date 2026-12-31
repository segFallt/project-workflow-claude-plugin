<!-- pw-version: 1.7.0 -->
# {project_name} — Project Reference

> **Purpose:** This file provides the AI coding agent with the information needed to navigate, understand, and modify the project codebase. It is the central configuration that all action prompts reference at runtime via `PROJECT.md § Section Name` patterns.

| File | Read when |
|------|-----------|
| [STANDARDS.md](STANDARDS.md) | A task designs, writes or reviews a change |
| [TEST-MATRIX.md](TEST-MATRIX.md) | A task runs or changes integration tests |
| [SPEC-MANIFEST.md](SPEC-MANIFEST.md) | A task makes tests from specifications |

---

## Overview

{architecture_overview — formatted as a readable description with ASCII diagram if provided}

---

## Source Control

| Setting | Value |
|---------|-------|
| Platform | `{platform}` |
| Instance | `{instance_url}` |
| Group / Organization | `{group}` |
| Group dashboard | `{group_dashboard}` |
| API base | `{api_base_url}` |
| Credential file | `<CONFIG_DIR>/.env` |

> See also: `## Container Registry` section below for registry URL and login command.

### Credential Loading

Credentials come from the environment first, otherwise from `<CONFIG_DIR>/.env` (optional when they are set in the environment):

```
API_TOKEN_ENV_VAR=<personal access token>
REVIEW_TOKEN_ENV_VAR=<review bot token — used only by code review skill>
```

> **Review token:** The code review skill uses `REVIEW_TOKEN_ENV_VAR` instead of the general token. See the review skill's Environment Setup for loading instructions.

Once configured, action skills read the `pw-{host}-api` reference section-by-section per the plugin's `shared/api-dispatch.md`, where `{host}` is the lowercase selected platform. **The `project-workflows` plugin ships a host-API reference for each supported host (`pw-gitlab-api`, `pw-github-api`, `pw-gitea-api`), also invocable directly.** Do not edit them; they document the standardized operation names used by the action skills.

---

## Repository Locations

{not-configured stanza}

---

## Repository Dependency Order

{not-configured stanza}

---

## Container Registry

{not-configured stanza}

---

## Tech Stacks Per Repo

{not-configured stanza}

---

## Cross-Cutting Concerns

{not-configured stanza}

---

## Domain Concepts

{not-configured stanza}

---

## Work Item Conventions

{not-configured stanza}

---

## Agent Model Tiering

{not-configured stanza}

---

## API Endpoints

{not-configured stanza}

---

## Database Schema

{not-configured stanza}

---

## Concurrent Session Isolation

{not-configured stanza}

---

## Local Development

{not-configured stanza}

---

## Design Documentation

{not-configured stanza}
