# Product Requirements Document — Multi-Tool Support

> What the plugin promises on each agent tool. The design that implements this PRD is in the [SDD](../design/multi-tool-support.md).

## Summary

One set of skills runs in Claude Code and in OpenCode V2. A team can use either tool, or mix them, on the same project configuration. This ships as version 2.0.0, which also renames every skill.

## Problem & context

Before this feature, the workflows ran only in Claude Code. OpenCode V2 could load the skills, but they failed there:

- Skills found plugin files through `${CLAUDE_PLUGIN_ROOT}`, which OpenCode leaves as plain text.
- A wait for CI could run without end when the poll script was not found.
- Instructions named Claude Code tools.
- OpenCode identifies a skill by its folder name, so a skill such as `code-review` could be silently replaced by another source's skill of the same name.
- Setup wrote its guide to `CLAUDE.md`, which OpenCode skips when the folder has an `AGENTS.md`.

## Users

Developers, project owners and operators who run the plugin's workflows (work items, development, code review, testing, documentation) on their repositories, and want to choose their agent tool.

| Tool | Status |
|------|--------|
| Claude Code | Supported |
| OpenCode V2 | Supported |
| OpenCode V1, Codex, Antigravity | Not supported or tested |

## Goals & non-goals

- **Goals:** Keep the same workflows on both tools. Keep Claude Code fully supported. Keep one set of skill files. Say plainly what is supported and what differs.
- **Non-goals:** Supporting other tools. Installing a single skill, because skills need `shared/` and `scripts/`. A JavaScript plugin for OpenCode.

## Requirements

### Skills and installation

1. The README lists each tool as supported, or as not supported or tested.
2. There is one set of skill files, with no copies or generated variants per tool.
3. Every skill name starts with `pw-`. The old names no longer work. `issue-creation` and `testing-prd` are removed; `pw-work-item` and `pw-testing-spec` replace them.
4. On OpenCode, a user installs the plugin by cloning it and adding its `skills` folder to the `skills` setting, and updates it by checking out a newer tag. The [README](../../README.md#opencode-v2) has the steps.

### Behavior on both tools

5. A skill finds the plugin's files. When a file is missing, it stops and reports the path it tried.
6. An access token set in the environment wins over the credential file, and the file is optional. Without a token, a skill that calls the repository host stops before it changes anything.
7. A step that needs a sub-agent's result starts after the result arrives. A sub-agent error is shown to the user, and the step is not treated as done.
8. A missing, cancelled or failed answer is not an approval. When no user can answer, the run changes nothing more and ends with `Approval missing:` and what it needs.
9. Waiting on CI and review activity follows the [cost controls PRD](cost-controls.md#waiting-on-ci-and-review-activity).

Requirements 5 to 8 are instructions to the model. No code in the plugin enforces them.

### Setup and upgrade

10. `pw-init` writes its guide to one instruction file: `AGENTS.md` when the project has one, otherwise `CLAUDE.md` or `.claude/CLAUDE.md`. It creates `CLAUDE.md` when there is neither, and never creates `AGENTS.md`. The guide says to start with `PROJECT.md`, to open only what a task needs and not to load the configuration files in every session. It does not list them. When `pw-init` writes it into a project whose `PROJECT.md` has no table of files, it adds the table in the same change, also in an upgrade. If the user declines, neither changes.
11. `pw-init` offers to move a guide that is already in a `CLAUDE.md` to `AGENTS.md`, and to remove a second copy.
12. When Claude Code would skip `AGENTS.md`, `pw-init` offers to add an `@AGENTS.md` import line (`@../AGENTS.md` in `.claude/CLAUDE.md`).
13. `pw-init` update mode moves a project to the new skill names and config version `1.7.0`. It replaces its guide with the current text and keeps the lines the user added to it. Where a new name would contradict a line about a removed skill, it proposes a correction or removal and the user decides. It shows the changes first and changes nothing if the user declines. It lists old names elsewhere, such as in permission rules, for the user to change, and says when `PRD-MANIFEST.md` is no longer read.
14. `pw-init` keeps the credential file out of git. A new setup adds a rule to the project's `.gitignore`, unless the repository already ignores the file, before it writes a token. Update mode offers a missing rule and changes nothing if the user declines. No token is written to a tracked file, or when git cannot tell whether the file is protected, and an existing credential file is never overwritten or printed.
15. `pw-init` writes to `PROJECT.md` only what skills use: for worktrees the base directory without instructions, no version tags and no spec locations. Spec locations go in `SPEC-MANIFEST.md`. Existing files keep these parts, and `pw-init` never removes them by itself, also not in a migration; only the split (requirement 16) does. A new setup writes `PROJECT.md` as a short manifest. The tech stack of each repository, the architecture facts (cross-cutting concerns, terminology, API endpoints, database schema), the work item conventions and local development go to files beside it, and a table at its top says when to read each file. A skipped section gets no file. The user can give the path of an existing document instead, which `pw-init` links to; setup leaves it unchanged. It does not overwrite a file that `PROJECT.md` does not link to. Update mode changes a section where its text is, puts a section that is filled for the first time, or a new repository, where the repository details are, and moves no section into a file, except in the split. It never regenerates or restructures a linked document that `pw-init` did not write: it makes only the edit the user asked for, after showing it. A configuration file that it creates gets its row in the table.
16. `pw-init` update mode can split an existing `PROJECT.md` into the layout of a new setup, from its menu, and asks about it after an upgrade that the user accepted while `PROJECT.md` still holds text that has a file. Declining that question keeps the upgrade. The split moves text word for word, leaves sections that are already linked, adds the table, replaces the guide as in requirement 13 and removes the parts that requirement 15 no longer writes, after keeping what only they say. It first shows the new `PROJECT.md`, the files and every line that would be gone, and the user can leave out sections or decline, which changes nothing. It writes and compares the files before it removes anything, keeps a copy of the old `PROJECT.md` outside the project, overwrites no file and commits nothing.

### Known differences

| Area | Claude Code | OpenCode V2 |
|------|-------------|-------------|
| Sub-agent models | `PROJECT.md § Agent Model Tiering` and plugin defaults | OpenCode's own agent settings. The plugin passes no model |
| Unattended runs | A question nobody can answer ends the run under requirement 8 | `opencode run` cannot ask the user questions: it cancels them and tells the model to carry on. It also rejects permission requests unless `--auto` is given, and was observed on 2.7.0 to exit with `0` after a refusal. Do not start a skill that needs approvals this way |
| Calling a skill | `/project-workflows:pw-<name>` | `@pw-<name>` in OpenCode's own screen. In `opencode run`, name the skill in the prompt |
| Poll script permission | The skill pre-approves it for one turn. Unattended loops need a rule | Commands are allowed by default. A project that restricts them must allow the script |
| Repeating a skill | `/loop` | `/automation` |
| Instruction file | Reads `AGENTS.md` from version 2.1.277, unless a `CLAUDE.md` file takes its place | Reads `AGENTS.md`, and `CLAUDE.md` in folders without one. Observed on 2.7.0: does not read `.claude/CLAUDE.md` or follow `@` imports |

### Project configuration

17. A project has one configuration, in `.project-workflows/` or `.claude/project-config/`, and both tools read it. The skills use `.project-workflows/` when it holds a `PROJECT.md`, otherwise `.claude/project-config/`. When both hold one, the user is told that the other is not read. When neither does, a skill that needs the configuration stops, names the folder it looked in, and says to start the session in the project root if the project is already configured, otherwise to run `pw-init`. `pw-init` sets up a new project in `.project-workflows/`, and says that everyone on the project needs plugin version 2.1.0 or later. When a guide that is already there names another folder, it shows the line and asks before changing it. A configuration that is replaced keeps its folder.
18. A project can move to `.project-workflows/` by hand, with the steps in the [README](../../README.md#moving-an-existing-project-to-project-workflows). `pw-init` does not move files.
19. A section or subsection of `PROJECT.md` can hold a link in place of its text, or a list with one link for each repository. The linked file is then its content, together with any notes below the link. A skill or sub-agent opens it only when a step needs the section, or when a table at the top of `PROJECT.md` says to read it for the task, and only for the repositories that the task touches. A relative link starts at the folder of `PROJECT.md`, and the file can be anywhere, also in another repository. A skill that changes such a section changes the linked file, or a note where it is. When the file is missing, the user is told which path was tried, and the skill asks before it changes anything on the host based on it. A `PROJECT.md` without links works as before. Links need plugin version 2.1.0 or later.

## Acceptance criteria

These are the criteria of the parent feature (code-agent-workspace/claude-code#3), brought up to date with what was built. They state the promised behavior. The [SDD](../design/multi-tool-support.md#verification-status) says which parts have been tested.

```gherkin
Feature: Skills that run on more than one agent tool

  Scenario: A workflow skill runs on OpenCode V2
    Given the plugin is installed in OpenCode V2 and the project is configured
    When the user asks pw-work-item to create a work item
    Then the item is created on the repository host with the same kind of content as on Claude Code

  Scenario: Existing behavior is kept on Claude Code
    Given a project configured with version 1.9.0 on Claude Code
    When the user upgrades, confirms the changes in pw-init update mode and runs a renamed workflow skill
    Then the run produces the same kind of outcome as before the upgrade

  Scenario: Declining the upgrade changes nothing
    Given a project configured with version 1.9.0
    When the user declines the changes that pw-init update mode shows
    Then the project's files are unchanged

  Scenario: A user chooses sub-agent models on OpenCode
    Given the user has defined a "pw-code-exploration" agent with a model in OpenCode
    When a skill dispatches code exploration on OpenCode V2
    Then the sub-agent runs on that model

  Scenario: An unavailable model is reported
    Given the user has set a model that their provider does not offer
    When a skill dispatches a sub-agent that uses it
    Then the user is shown the error
    And the step is not treated as done

  Scenario Outline: A skill finds its files
    Given the plugin is installed in <tool>
    When a skill needs a repository-host recipe
    Then the recipe is read from the installed plugin

    Examples:
      | tool        |
      | Claude Code |
      | OpenCode V2 |

  Scenario: The plugin's skills do not clash with another source
    Given the plugin is installed in OpenCode V2
    And another source provides a skill named "code-review"
    When the user runs "pw-code-review"
    Then the plugin's skill runs

  Scenario: An unattended run does not assume an approval
    Given a workflow skill is running unattended on OpenCode V2
    When it reaches a step that needs the user's approval
    Then the run ends without taking that step
    And its output says which approval is needed

  Scenario: Setup writes where both tools read
    Given a project that has an AGENTS.md file and no plugin guide
    When the user runs pw-init
    Then the plugin's guide is in AGENTS.md

  Scenario: Claude Code still loads the guide
    Given a project that has both an AGENTS.md and a CLAUDE.md file
    When the user runs pw-init and accepts the import line
    Then Claude Code loads the plugin's guide

  Scenario: Support is described honestly
    When a user reads the README
    Then each tool is listed as supported, or as not supported or tested
```

The other OpenCode model cases are in the [cost controls PRD](cost-controls.md#acceptance-criteria).

## Definition of Done

- [ ] All work items of the feature are closed.
- [ ] `pw-work-item`, `pw-development` and `pw-code-review` have each completed a real run on OpenCode V2 and on Claude Code.
- [ ] This PRD and the [SDD](../design/multi-tool-support.md) match the shipped behavior.
- [ ] Version 2.0.0 is released.

## Out of scope

- OpenCode V1, Codex and Antigravity.
- Changing what the workflows do on Claude Code, beyond the new names and the removed skills.

## Dependencies & open questions

- The real runs on both tools and the release belong to #92.
- Whether an unattended run stops at an approval depends on the model following the instruction. The recorded runs are too few to prove it.
