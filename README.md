# project-workflows

Reusable workflow skills for code review, development, testing, and issue management across any project.

## Overview

`project-workflows` is a plugin for Claude Code and OpenCode V2 that provides 11 skills covering the full development lifecycle. Skills follow a coordinator + sub-agent pattern: a top-level skill orchestrates a task, makes the repository-host API calls itself, and delegates exploration, implementation, and review to specialised sub-agents.

The plugin is project-agnostic — it reads project-specific configuration from files in one folder, `.project-workflows/` when it holds a `PROJECT.md` and `.claude/project-config/` otherwise (scaffolded by the `pw-init` skill), rather than hard-coding any project details.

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
- A repository host access token in `API_TOKEN_ENV_VAR` (`pw-code-review` looks for `REVIEW_TOKEN_ENV_VAR` first). A token set in the environment wins; otherwise it is read from `.env` in the configuration folder, which is optional. Without a token, skills stop before changing anything
- On a shared account, where the `pw-code-review` token belongs to the author of a change request, the host may refuse the approval. The review still counts: the skill says that it passed and that another account has to approve if your project requires it. Where the host accepts the author's approval, it does not replace a second person's
- `python3` (standard library only) — runs the bundled `scripts/poll-until-change.py`, which waits on CI and review activity for `pw-development`, `pw-code-review` and the testing skills. While a skill waits for CI or review, it reads a message you send when the current wait command ends, up to 9 minutes later. In Claude Code, press `Esc` after sending the message to have it read at once; this interrupts the current wait
- For unattended CI/review loops, allow the poll script permanently in your Claude Code settings. The skills pre-approve it only for the turn that invokes them:
  ```json
  { "permissions": { "allow": ["Bash(python3 */scripts/poll-until-change.py *)"] } }
  ```

## Shared accounts

`pw-development`, `pw-code-review` and a person can use the same repository host account. The two skills start their comments with a role marker and decide by it, not by the account, so each reacts to what the other or a person writes and not to its own comments.

- GitHub and Gitea do not let an account approve its own pull request, so `pw-code-review` needs a second account in `REVIEW_TOKEN_ENV_VAR` to approve there.
- A resolved thread ends a wait on GitLab and Gitea. GitHub's REST API does not report it, so it does not end one there.
- A comment that quotes a marker still counts. A comment that starts with a marker is taken for that skill's own.

The [review collaboration PRD](docs/product/review-collaboration.md) describes who reacts to whom, what the agents leave alone and what differs between hosts.

## Installation

1. Register the marketplace directly from the git repository:
   ```bash
   claude plugin marketplace add https://github.com/segFallt/project-workflow-claude-plugin.git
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

This creates the following files in `.project-workflows/`. A project that already has its configuration in `.claude/project-config/` keeps using that folder; you can [move it](#moving-an-existing-project-to-project-workflows) if you want to. Everyone on a project needs plugin version 2.1.0 or later to read `.project-workflows/`.

| File | Purpose |
|------|---------|
| `PROJECT.md` | Short manifest: project overview, repositories, API credentials, and a table that says when to read each of the other files |
| `REPOSITORY-<NAME>.md` | Tech stack, key paths, commands and CI stages of one repository |
| `ARCHITECTURE.md` | Cross-cutting concerns, terminology, API endpoints and database schema |
| `WORK-ITEM-CONVENTIONS.md` | Work item hierarchy, lifecycle and comment conventions |
| `LOCAL-DEVELOPMENT.md` | How to start and run the project locally |
| `STANDARDS.md` | Shared, severity-graded engineering standards (Universal Principles + per-repo) applied by `pw-code-review`, `pw-development`, and `pw-work-item` |
| `TEST-MATRIX.md` | Static test matrix for the `pw-testing-static` skill |
| `SPEC-MANIFEST.md` | Spec discovery rules (PRDs, issues, `.feature` files) for the `pw-testing-spec` skill |
| `.env.example` | Environment variable template for API tokens |

Populate these files with your project's details. All other skills read from them at runtime — no further configuration required.

`REPOSITORY-<NAME>.md`, `ARCHITECTURE.md`, `WORK-ITEM-CONVENTIONS.md` and `LOCAL-DEVELOPMENT.md` are written for what you fill in. If you already have a document on one of these subjects, give `pw-init` its path: `PROJECT.md` then links to it, and setup leaves the document unchanged. A project whose `PROJECT.md` holds these details itself keeps that layout until you [split it](#splitting-an-existing-projectmd).

A section of `PROJECT.md` can link to a document instead of holding the text. A skill then opens the document only when it needs the section:

```markdown
## API Endpoints

[API endpoints](api-endpoints.md)
```

A relative link starts at the folder of `PROJECT.md`. The document can be anywhere, also in another repository. Everyone on the project then needs plugin version 2.1.0 or later: older versions do not have this rule.

`pw-init` also writes a short guide to the plugin, which points to `PROJECT.md`, into one instruction file: `AGENTS.md` if the project has one, otherwise `CLAUDE.md` or `.claude/CLAUDE.md` (it creates `CLAUDE.md` if there is neither). OpenCode does not read `.claude/CLAUDE.md`. Claude Code reads `AGENTS.md` by itself from version 2.1.277 (2.1.281 on Amazon Bedrock or with telemetry disabled), but not when a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` is in the project folder or above it; `pw-init` then offers to add an `@AGENTS.md` import line.

## Splitting an existing `PROJECT.md`

To move the details of a long `PROJECT.md` into the files above, run `pw-init` and choose "Split PROJECT.md into files". `pw-init` also offers this after an upgrade, and declining keeps the upgrade.

The split moves your text word for word, adds the table and replaces the plugin's guide, keeping your lines in it. It removes the worktree instructions, version tags and spec locations that `pw-init` no longer writes, and keeps the base directory for worktrees and the facts that only those parts say. You first see the new `PROJECT.md`, the files and every line that would be gone, and can leave out sections or decline. A temporary copy of the old `PROJECT.md` is kept outside the project. Nothing is committed. Everyone on the project then needs plugin version 2.1.0 or later.

## Moving an existing project to `.project-workflows/`

The move is optional: a configuration in `.claude/project-config/` keeps working. Everyone on the project needs plugin version 2.1.0 or later.

One person makes the move, from the project root, while no workflow skill is running. First, check that git does not track the token file:

```bash
git ls-files -- .claude/project-config/.env
```

If this prints the file, run `git rm --cached .claude/project-config/.env`, and replace the token if it was ever pushed. A pull of that change deletes the file, so everyone, including you, moves theirs out of the repository before they switch branches or pull, and puts it in `.project-workflows/.env` afterwards instead of running the command for the token file below.

Then:

1. Make sure `.gitignore` has both `.claude/project-config/.env` and `.project-workflows/.env`, each on a line of its own, and add whichever is missing. Teammates still have their token file at the old path. If `.gitignore` has an exception (`!`) line for the old `.env.example`, add one for `.project-workflows/.env.example`.
2. Move the shared files. The token file stays where it is:

   ```bash
   mkdir .project-workflows &&
     mv .claude/project-config/*.md .claude/project-config/.env.example .project-workflows/
   ```

   If `mkdir` says that the folder exists, nothing moves. When it holds a `PROJECT.md`, the project already uses it: compare the files instead of moving them. When it holds none, check that it has no files of the same names, then run the `mv` command alone. If you have no `.env.example`, `mv` says so and still moves the other files.

3. Find the places that name the old folder, and change them:

   ```bash
   git grep -nF --untracked --no-exclude-standard '.claude/project-config'
   ```

   Outside a git repository, use `grep -rnF '.claude/project-config' .` instead. A relative link from another file, such as `project-config/PROJECT.md` in `.claude/CLAUDE.md`, does not hold the full path, so search for `project-config/` too.

   The places include the credential file in `PROJECT.md` and the "Config directory" line of the guide in `CLAUDE.md` or `AGENTS.md`. Permission rules in `.claude/settings.json` can name it too, and in `.claude/settings.local.json`, which each person changes for themselves. The old line in `.gitignore` stays. So does a `deny` rule for the old token file: add a second one for the new path.
4. Correct the relative links in the moved files, because the new folder is one level higher. `../../docs/` becomes `../docs/`. A link to a file in `.claude/`, such as `../CLAUDE.md`, becomes `../.claude/CLAUDE.md`. Links between the moved files stay.
5. Run `git status --short --untracked-files=all`. It must not list a `.env` file, apart from the staged removal (`D`) of a token file that was tracked. Then commit the moved files, the changed lines and `.gitignore` together. If git ignored the whole old folder, it sees the files in the new one: commit them, or ignore them too with a `.project-workflows/` line in `.gitignore`.

After the change is merged, everyone on the project, including the person who made the move:

1. Updates the plugin to version 2.1.0 or later, and pulls the change.
2. Moves their own token file, if they have one:

   ```bash
   mv -n .claude/project-config/.env .project-workflows/.env
   ```

   Until then, the skills find no token in the file. A token in the environment works without this step.
3. Changes the old folder in their own `.claude/settings.local.json`, if it is named there.

Special cases:

- **Token file elsewhere:** when `PROJECT.md` names a credential file outside the old folder, that path stays. Leave out the steps for the ignore rule and the token file.
- **Another file name:** when the token file is not named `.env`, use its name wherever these steps name the `.env` file.
- **Configuration that was not in git:** a pull does not move a teammate's copy. If the files are now committed, teammates move their token file and delete the other files in their old folder. If git still ignores them, each person makes the whole move, both lists of steps, in their own checkout; their old folder works until then.
- **Branches from before the move:** git does not ignore the new place there, so do not add the moved token file to git. If the configuration was in git, the skills also find no token in the file there, because it has moved.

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

1. Clone the repository at a release tag (`v2.0.0` or later, or `v2.1.0` or later if a project keeps its configuration in `.project-workflows/`):
   ```bash
   git clone --branch v2.0.2 https://github.com/segFallt/project-workflow-claude-plugin.git ~/project-workflow-claude-plugin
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

Check out the newer tag (`v2.0.2` in this example), then restart OpenCode:

```bash
git -C ~/project-workflow-claude-plugin fetch --tags
git -C ~/project-workflow-claude-plugin checkout v2.0.2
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
claude plugin marketplace add https://github.com/segFallt/project-workflow-claude-plugin.git
```

To pin to a specific tagged release, clone at the desired tag and register using `$HOME` or a full `/absolute/path`:

```bash
git clone --branch v1.0.0 https://github.com/segFallt/project-workflow-claude-plugin.git $HOME/project-workflow-claude-plugin
claude plugin marketplace add $HOME/project-workflow-claude-plugin
```

> **Note:** The path passed to `marketplace add` must resolve to an absolute path starting with `/`. `$HOME` and `~` both work because the shell expands them before Claude sees the value — but a relative path (e.g. `./project-workflow-claude-plugin`) will cause a `Marketplace file not found` error. Do not move or delete the cloned directory after registration.

### Updating the plugin

**Tracking latest (installed from git URL):**

Automatic updates are off by default for this marketplace. To turn them on, open `/plugin`, go to the "Marketplaces" tab, select the marketplace and turn on auto-update. To update by hand, run these commands, then restart Claude Code:

```bash
claude plugin marketplace update project-workflows-marketplace
claude plugin update project-workflows@project-workflows-marketplace
```

Pass the scope you installed with to the second command, for example `--scope project`. If you installed the plugin at more than one scope, run it once for each.

**Pinned to a specific version (installed from local clone):**

Fetch the new tags and check out the desired version, then the plugin is updated in-place (no reinstall needed):

```bash
git -C $HOME/project-workflow-claude-plugin fetch --tags
git -C $HOME/project-workflow-claude-plugin checkout v1.0.0
```

### Release history

All releases are listed on the [GitHub Releases page](https://github.com/segFallt/project-workflow-claude-plugin/releases). See [CHANGELOG.md](CHANGELOG.md) for detailed release notes.
