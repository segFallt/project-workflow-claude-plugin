# project-workflows

Reusable workflow skills for code review, development, testing, and issue management across any project.

## Overview

`project-workflows` is a plugin for Claude Code and OpenCode V2 that provides 11 skills covering the full development lifecycle. Skills follow a coordinator + sub-agent pattern: a top-level skill orchestrates a task, makes the repository-host API calls itself, and delegates exploration, implementation, and review to specialised sub-agents.

The plugin is project-agnostic — it reads project-specific configuration from files in `.claude/project-config/` (scaffolded by the `pw-init` skill) rather than hard-coding any project details.

## Supported Tools

| Tool | Status |
|------|--------|
| Claude Code | Supported |
| OpenCode V2 | Supported |
| OpenCode V1, Codex, Antigravity | Not supported or tested |

For OpenCode installation, updating and usage, see [OpenCode V2](#opencode-v2).

## Available Skills

| Skill | Description |
|-------|-------------|
| `pw-init` | Set up a new project to use the plugin — scaffolds config files |
| `pw-code-review` | Review all open change requests across configured repositories |
| `pw-development` | Implement a feature, bug fix, or task from an issue |
| `pw-work-item` | Create a work item from a description, or refine existing work items toward ready — one shared, requirements-aware quality engine |
| `pw-plain-language` | Guidance to keep generated prose from reading as LLM-written (user-invoked) |
| `pw-documentation` | Author and update right-sized project docs (BRD/PRD/SDD/TSD) from templates |
| `pw-testing-spec` | Run integration tests generated from specs — PRDs, issues, and Gherkin `.feature` criteria |
| `pw-testing-static` | Run integration tests using a static test matrix |
| `pw-gitlab-api` | Reference skill for GitLab REST API operations (MRs, issues, notes, branches) |
| `pw-github-api` | Reference skill for GitHub REST API operations (PRs, issues, reviews, branches) |
| `pw-gitea-api` | Reference skill for Gitea REST API operations (PRs, issues, comments, branches) |

## Prerequisites

- [Claude Code CLI](https://claude.ai/code) installed (`npm install -g @anthropic-ai/claude-code`)
- `curl` and `git` — used by the skills for host API calls and repository operations
- A repository host access token in `API_TOKEN_ENV_VAR` (`pw-code-review` looks for `REVIEW_TOKEN_ENV_VAR` first). A token set in the environment wins; otherwise it is read from `.claude/project-config/.env`, which is optional. Without a token, skills stop before changing anything
- `python3` (standard library only) — runs the bundled `scripts/poll-until-change.py`, which waits on CI and review activity for `pw-development`, `pw-code-review` and the testing skills. While a skill waits for CI or review, it reads a message you send when the current wait command ends, up to 9 minutes later. In Claude Code, press `Esc` after sending the message to have it read at once; this interrupts the current wait
- For unattended CI/review loops, allow the poll script permanently in your Claude Code settings. The skills pre-approve it only for the turn that invokes them:
  ```json
  { "permissions": { "allow": ["Bash(python3 */scripts/poll-until-change.py *)"] } }
  ```

## Installation

1. Register the marketplace directly from the git repository:
   ```bash
   claude plugin marketplace add https://gitlab.n3.pingleberry.com/code-agent-workspace/project-workflow-claude-plugin.git
   ```

2. Install the plugin (project scope recommended):
   ```bash
   claude plugin install project-workflows@project-workflows-marketplace --scope project
   ```

3. Verify the installation:
   ```bash
   claude plugin list
   ```

## Getting Started

Run the `pw-init` skill to scaffold configuration files for your project:

```
/project-workflows:pw-init
```

This creates the following files in `.claude/project-config/`:

| File | Purpose |
|------|---------|
| `PROJECT.md` | Project overview, repositories, API credentials, team context |
| `STANDARDS.md` | Shared, severity-graded engineering standards (Universal Principles + per-repo) applied by `pw-code-review`, `pw-development`, and `pw-work-item` |
| `TEST-MATRIX.md` | Static test matrix for the `pw-testing-static` skill |
| `SPEC-MANIFEST.md` | Spec discovery rules (PRDs, issues, `.feature` files) for the `pw-testing-spec` skill |
| `.env.example` | Environment variable template for API tokens |

Populate these files with your project's details. All other skills read from them at runtime — no further configuration required.

`pw-init` also writes a short guide to the plugin into one instruction file: `AGENTS.md` if the project has one, otherwise `CLAUDE.md` or `.claude/CLAUDE.md` (it creates `CLAUDE.md` if there is neither). OpenCode does not read `.claude/CLAUDE.md`. Claude Code reads `AGENTS.md` by itself from version 2.1.277 (2.1.281 on Amazon Bedrock or with telemetry disabled), but not when a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` is in the project folder or above it; `pw-init` then offers to add an `@AGENTS.md` import line.

## Usage

Once configured, invoke skills using the Claude Code slash command syntax:

```
/project-workflows:pw-code-review
/project-workflows:pw-development
/project-workflows:pw-work-item
/project-workflows:pw-testing-spec
/project-workflows:pw-testing-static
```

The API reference skills (`pw-gitlab-api`, `pw-github-api`, `pw-gitea-api`) are read section-by-section by other skills (only the operations each skill needs); they are still invocable directly.

### Sub-agent models

On Claude Code, every sub-agent dispatch passes a model chosen by a fixed rule ([`shared/model-tiering.md`](shared/model-tiering.md)), never ad hoc. Defaults as of this release (`shared/model-tiering.md` is authoritative):

| Sub-agent role | Keys | Default |
|----------------|------|---------|
| Read-heavy work | `code-exploration`, `doc-authoring`, `test-writing` | `sonnet` |
| Code writing and review | `implementation`, `review-feedback`, `bug-fix`, `code-review-initial`, `code-review-re-review` | `inherit` (the session model) |

- A default never raises cost: if it is a higher tier than your session model (`haiku` < `sonnet` < `opus`), or the session model can't be determined, the sub-agent inherits the session model.
- **Project override:** list keys in the optional `## Agent Model Tiering` section of `PROJECT.md` (set up by `pw-init`) with `haiku`, `sonnet`, `opus` or `inherit`. An override is used as-is, without the cap. Unlisted keys keep the default; an invalid row is ignored with a warning.
- **User setting:** when `CLAUDE_CODE_SUBAGENT_MODEL` is set (to anything but `inherit`), it takes precedence over the plugin defaults; only a `PROJECT.md` override still applies. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` overrides everything.
- Delegations without a sub-agent prompt file (test writing and linting in the testing skills) never get a plugin-chosen model: they use `CLAUDE_CODE_SUBAGENT_MODEL` if set, else the session model.

#### On OpenCode

The tiers, `PROJECT.md § Agent Model Tiering` and the variables above do not apply. Set models with OpenCode's [agent settings](https://opencode.ai/docs/agents/). A skill dispatches the agent `pw-<role>` if you have defined it, where `<role>` is a key from the table above, and the built-in `general` agent otherwise. Delegations without a sub-agent prompt file always use `general`.

```jsonc
// opencode.json(c) in the project, or ~/.config/opencode/opencode.json(c) for all projects
{
  "agents": {
    // every sub-agent dispatched as "general"
    "general": { "model": "<provider>/<model>" },
    // one role
    "pw-code-exploration": {
      "description": "Reads code for project-workflows skills",
      "mode": "subagent",
      "model": "<provider>/<model>",
      // like "general", it may not ask the user questions
      "permissions": [{ "action": "question", "resource": "*", "effect": "deny" }]
    }
  }
}
```

- `mode` is required. Without it, OpenCode treats a new agent as a primary agent and does not offer it as a sub-agent, so skills use `general` instead.
- Keep the `permissions` rule. Without it, a new agent may ask the user questions.
- A sub-agent whose agent has no `model` runs on the session's model. That includes a `pw-<role>` agent: it does not take `general`'s model.
- A project's config overrides your global config. If a project commits a model for an agent, your global setting for that agent has no effect in that project. Teams whose members use different providers should leave these settings out of the project's config.

## OpenCode V2

### Prerequisites

[OpenCode](https://opencode.ai/docs/) V2, plus `python3`, `git`, `curl` and a repository host access token, as for Claude Code (see [Prerequisites](#prerequisites)).

### Installing on OpenCode

1. Clone the repository at a release tag (`v2.0.0` or later):
   ```bash
   git clone --branch v2.0.0 https://gitlab.n3.pingleberry.com/code-agent-workspace/project-workflow-claude-plugin.git ~/project-workflow-claude-plugin
   ```

2. Add the clone's `skills` folder to `opencode.json` (`~/.config/opencode/opencode.json` applies to every project):
   ```json
   { "skills": ["~/project-workflow-claude-plugin/skills"] }
   ```
   Use a full path or `~/`: OpenCode resolves a relative path from the folder it is started in, not from the config file. Keep the clone complete, because the skills use `shared/` and `scripts/` beside `skills/`.

3. Restart OpenCode, including its shared background server:
   ```bash
   opencode service restart
   ```

### Updating on OpenCode

Check out the newer tag (`v2.0.1` in this example), then restart OpenCode:

```bash
git -C ~/project-workflow-claude-plugin fetch --tags
git -C ~/project-workflow-claude-plugin checkout v2.0.1
opencode service restart
```

### Calling a skill

In OpenCode's own screen, type `@pw-code-review` and pick the skill from the list, or ask for the task. `opencode run` does not turn an `@` mention into a skill, so name the skill in the prompt there:

```bash
opencode run "use the pw-code-review skill"
```

Set up a new project with `pw-init` first (see [Getting Started](#getting-started) for the files it creates).

### Permissions

OpenCode allows commands by default, so no rule is needed. It asks before its file-reading tool opens a `.env` file.

A project that restricts commands must allow the commands the skills run, including the poll script. The last matching rule wins, so put the allow rule after the restricting one. Write the path to the clone in full, because OpenCode does not expand `~` in a shell rule, and `*` in place of the folder would match other commands too:

```json
{ "permissions": [{ "action": "shell", "resource": "python3 /home/you/project-workflow-claude-plugin/scripts/poll-until-change.py *", "effect": "allow" }] }
```

### Unattended runs

`opencode run` cancels questions and rejects permission requests. `--auto` approves the permissions that are not explicitly denied.

Do not start a skill that needs your approval, such as `pw-development`, with `opencode run`. The skills are told to stop at such a step, but that depends on the model following the instruction. `opencode run` exits with `0` even when something was refused, so a script has to read the output.

## Versioning & Releases

This plugin uses [Semantic Versioning](https://semver.org/). Releases are tagged with `v<major>.<minor>.<patch>` (e.g., `v1.0.0`).

### Installing a specific version

The standard install uses the git repository URL directly and pulls the latest `main`:

```bash
claude plugin marketplace add https://gitlab.n3.pingleberry.com/code-agent-workspace/project-workflow-claude-plugin.git
```

To pin to a specific tagged release, clone at the desired tag and register using `$HOME` or a full `/absolute/path`:

```bash
git clone --branch v1.0.0 https://gitlab.n3.pingleberry.com/code-agent-workspace/project-workflow-claude-plugin.git $HOME/project-workflow-claude-plugin
claude plugin marketplace add $HOME/project-workflow-claude-plugin
```

> **Note:** The path passed to `marketplace add` must resolve to an absolute path starting with `/`. `$HOME` and `~` both work because the shell expands them before Claude sees the value — but a relative path (e.g. `./project-workflow-claude-plugin`) will cause a `Marketplace file not found` error. Do not move or delete the cloned directory after registration.

### Updating the plugin

**Tracking latest (installed from git URL):**

Claude Code pulls marketplace updates automatically at the start of each session. To force an immediate update, re-run the original `marketplace add` command — it will refresh the local clone:

```bash
claude plugin marketplace add https://gitlab.n3.pingleberry.com/code-agent-workspace/project-workflow-claude-plugin.git
```

If your version of Claude Code includes the `update` subcommand, you can also use it as a shorthand:

```bash
claude plugin update project-workflows
```

Note: the `update` subcommand may not be available in all versions of Claude Code — use the `marketplace add` approach above if it is not.

**Pinned to a specific version (installed from local clone):**

Fetch the new tags and check out the desired version, then the plugin is updated in-place (no reinstall needed):

```bash
git -C $HOME/project-workflow-claude-plugin fetch --tags
git -C $HOME/project-workflow-claude-plugin checkout v1.0.0
```

### Release history

All releases are listed on the [GitLab Releases page](https://gitlab.n3.pingleberry.com/code-agent-workspace/project-workflow-claude-plugin/-/releases). See [CHANGELOG.md](CHANGELOG.md) for detailed release notes.

### Creating a release (maintainers)

See [docs/contributing/releasing.md](docs/contributing/releasing.md) for the full release process.
