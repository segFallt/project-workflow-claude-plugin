# Software Design Document — Multi-Tool Support

> How one set of skills runs on Claude Code and OpenCode V2, why, and how to add another tool. Implements the [PRD](../product/multi-tool-support.md). It links to the [cost controls SDD](cost-controls.md) and the [progressive disclosure SDD](progressive-disclosure.md) for what they already describe.

## Overview

The skills are Markdown that a model follows. Both tools can load them. The design keeps the skills free of tool names and puts what differs in a few places.

## Architecture

| Difference | Where it is handled |
|------------|---------------------|
| Tool names and call settings | `shared/tool-mapping.md` |
| Finding plugin files | The `Plugin root:` lines in `SKILL.md` |
| Sub-agent models | `shared/model-tiering.md` (Claude Code), agent settings (OpenCode) |
| Instruction files | `skills/pw-init/references/instruction-file.md` |
| Installation | `README.md` |

No code is specific to a tool. Claude Code loads the plugin through the manifests in `.claude-plugin/`. OpenCode reads the `skills/` folder of a clone through its `skills` setting, and the skills reach `shared/` and `scripts/` beside it.

## Design rules

These rules come from code-agent-workspace/claude-code#3.

| Rule | Reason | Check |
|------|--------|-------|
| One set of skills, with no copies or generated variants per tool | A change is made once, and the tools cannot drift apart | None |
| Skills describe actions. One mapping file says how each tool performs them | Adding a tool extends one file instead of editing every skill (#83) | Smoke test check 8 fails on a fixed list of Claude Code names, such as `AskUserQuestion` and `run_in_background`, in `skills/` or `shared/`, outside `tool-mapping.md` and `model-tiering.md`. Other names need review |
| Skills find plugin files on both tools. Claude Code's documented variable is used where it works, with a fallback to the skill's own folder | The variable is documented, and Claude Code matches the poll script's pre-approval against the path it gives. OpenCode leaves it as plain text (#82) | Check 4 resolves the pointers. Nothing tests the fallback |
| No workflow logic in a tool's plugin code, no required hooks, and no root-level `rules/` folder or `hooks.json` | Behavior placed there would exist on one tool only, or need a version per tool | None |
| Existing Claude Code projects keep working after setup runs in update mode | The rename is breaking, and projects hold skill names in their own files (#85) | None |

## Components

### Plugin root

Seven skills need plugin files outside their own folder, and each states the plugin root: `pw-code-review`, `pw-development`, `pw-documentation`, `pw-init`, `pw-testing-spec`, `pw-testing-static` and `pw-work-item`. The three host-API skills and `pw-plain-language` need none.

The rule, its OpenCode fallback and the `{plugin_root}` placeholder for sub-agent prompts are described in [cost controls § Plugin root rule](cost-controls.md#plugin-root-rule) and [progressive disclosure](progressive-disclosure.md) ("CLI-first consumption"). Shared modules and sub-agent prompts never work out the root themselves.

### `shared/tool-mapping.md`

The [mapping file](../../shared/tool-mapping.md) holds one row per action and one column per tool: dispatch a sub-agent, choose its model, ask the user, run one long command, load another skill, and repeat a skill on a timer. It names the tool versions it was checked against.

It also holds two rules for every tool:

- **Wait for sub-agent results.** Results arrive in a later turn. The coordinator does not poll. An error is shown to the user, and the step is not done.
- **No answer is not an approval.** This exists because `opencode run` cancels a question and tells the model to "make reasonable assumptions", which would skip approvals such as the design approval in `pw-development`. The rule ends the run with `Approval missing:`, and overrides any loop or exit instruction in a skill.

Skills reach the file in two ways. `pw-code-review`, `pw-development`, `pw-testing-spec`, `pw-testing-static` and `pw-work-item` read `shared/environment-setup.md`, which points to it. `pw-init` and `pw-documentation` point to it directly. A skill body says what to do ("dispatch a sub-agent"), and the model looks up how.

### Sub-agent dispatch

| | Claude Code | OpenCode V2 |
|---|-------------|-------------|
| Tool | `Agent` | `subagent` |
| Which agent | No agent named by the plugin | `pw-<role>` when it is an available sub-agent, otherwise `general`. Also `general` for a dispatch with no role, or after an unknown-agent error |
| Model | Passed per `shared/model-tiering.md` | Never passed. The agent's settings choose it, else the session's model |
| Result | Background by default. It arrives in a later turn | Always background. It arrives in a later turn |

`<role>` is the tier key, such as `code-exploration`. The model rules for both tools are in [cost controls § Data flow](cost-controls.md#data-flow). The README shows the [OpenCode agent settings](../../README.md#on-opencode): a custom agent needs `mode: "subagent"`, and needs a rule that denies `question` if it must not ask the user.

OpenCode's documentation says `general` cannot launch sub-agents. On 2.7.0 it was observed that it can, two levels down (#88). The plugin does not rely on either: coordinators dispatch from the main session.

### Commands and the access token

`shared/poll-wait.md` asks for one foreground command, and the mapping gives each tool a 600000 ms timeout. See [cost controls § Wait mode and permissions](cost-controls.md#wait-mode-and-permissions).

Neither tool can be relied on to keep a variable from one command to the next. So each command that uses the token loads it first, with the two lines in the host API's `## Authentication` section (#84):

```bash
[ -n "$<API_TOKEN_ENV_VAR>" ] || <API_TOKEN_ENV_VAR>=$(. <ENV_FILE_PATH> && printf %s "$<API_TOKEN_ENV_VAR>")
: "${<API_TOKEN_ENV_VAR>:?not set in the environment or <ENV_FILE_PATH>}"
```

The first line reads one variable from the file in a subshell, so an empty entry cannot erase a token from the environment. The second stops the command when there is no token. The path must contain a `/`, because `.` in `sh` and `zsh` does not look for a bare file name in the current folder.

### Instruction file

`pw-init` writes its guide block to one file. The full rules are in [instruction-file.md](../../skills/pw-init/references/instruction-file.md). The reasons:

- OpenCode reads `CLAUDE.md` only in a folder without an `AGENTS.md`, so the block goes to `AGENTS.md` when there is one.
- OpenCode does not follow `@` imports (observed on 2.7.0), so the block itself must be in `AGENTS.md`, not an import of it.
- By default Claude Code skips `AGENTS.md` when a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` is in the project folder or above it, unless one of them imports it. `pw-init` then offers the import line.
- Symlinks can make these names one file. `pw-init` tests each pair with `test -ef`, counts one file once, and never moves a block between two names of the same file or makes a file import itself.
- A block found in two files is offered for removal from the one that is not the target.

### Skill names

OpenCode takes a skill's ID from its folder, and a later source with the same ID wins. Explicit `skills` entries are registered last. A generic name therefore replaces, or is replaced by, a skill of the same name without notice. Every skill has the `pw-` prefix, and `.ci/validate-frontmatter.ts` fails when a folder name and `name:` differ.

Projects hold the old names, so `pw-init` update mode has a step for them ([update-mode.md](../../skills/pw-init/references/update-mode.md), "1.7.0 step"):

- **Config files:** names are replaced in place.
- **Guide block:** replaced with the current text, not renamed. Renaming kept the old descriptions around the new names, so the table named one skill in two rows (#98). The plugin ships no copy of older blocks, so update-mode.md, "Replacing the guide", lists which lines are the plugin's. All other lines are kept, with old names in them replaced, and the preview shows the lines that go. The split of `PROJECT.md` into files replaces the guide by the same rules.
- **Removed skills:** where the replacement would contradict the line around it, `pw-init` proposes a correction and the user decides.

## Data flow

A workflow run, with the steps that differ:

1. The tool loads `SKILL.md`. Claude Code fills in `${CLAUDE_PLUGIN_ROOT}`. OpenCode leaves it and adds the skill's base directory, from which the skill works out the root.
2. The skill reads `shared/tool-mapping.md` and follows the column for its tool.
3. It finds the configuration folder with [`shared/config-location.md`](../../shared/config-location.md) and reads the project configuration there. Both tools use the same files. Sub-agents get the folder's full path from the skill that dispatches them.
4. It dispatches sub-agents and continues when their results arrive.
5. It asks the user where the workflow needs a decision. With nobody to answer, the run ends.
6. It calls the repository host with `curl`, and waits with the poll script.

## Interfaces & contracts

The plugin uses these parts of a tool. A new tool has to offer each one, or the mapping has to say what to do instead:

- Loading a skill from `skills/<name>/SKILL.md`, with a way to find that folder.
- Reading files and running shell commands, including one command that lasts up to 540 seconds.
- Dispatching a sub-agent and receiving its result.
- Asking the user a question.
- Loading another skill, and repeating a skill on a timer (optional: `pw-code-review` still runs without it).

## Data model

The config version (`pw-version`) is `1.7.0`, raised for the new skill names, not for a structure change. A project has one configuration folder: `.project-workflows/` when it holds a `PROJECT.md`, otherwise `.claude/project-config/`. `pw-init` sets up new projects in `.project-workflows/`. Both tools share it and `.state-tracking/`. OpenCode's agent settings live in OpenCode's own config, not in the plugin's.

## Error handling & failure modes

| Failure | Response |
|---------|----------|
| A plugin file is missing | The skill stops and reports the path |
| `${CLAUDE_PLUGIN_ROOT}` is not filled in and the model ignores the fallback text | The file is not found. Seen with a small model (see Verification status) |
| A sub-agent ends with an error, such as an unavailable model | The user sees the error. On OpenCode this arrives after the dispatch, not at it |
| An unknown agent on OpenCode | Dispatch `general` |
| Nobody can answer a question | The run ends with `Approval missing:`. This depends on the model following the rule |
| No access token | The skill stops before any change |
| No configuration in either folder | The skill stops, names the folder it looked in and says to run `pw-init`, or to start in the project root. This depends on the model following the rule |
| A configuration in both folders | `.project-workflows/` is used, and the user is told that the other is not read |
| The poll script cannot run | The wait stops and shows the error ([cost controls](cost-controls.md), "Error handling & failure modes") |
| A project on OpenCode restricts shell commands | The commands are denied, or need approval, until the project allows them ([README](../../README.md#permissions)) |
| A project commits a model for an OpenCode agent | A person's global setting for that agent has no effect in that project |

## Adding another tool

1. **Add a column** to `shared/tool-mapping.md`, and record the version checked. Check that the two rules above hold on the tool. Say in `shared/model-tiering.md` how the tool chooses models. Add the tool's own tool names to smoke test check 8 where they are unambiguous.
2. **Check how the tool loads skills and instructions**, in its current documentation and in a clean install:
   - which name identifies a skill, and what happens when two skills share it
   - whether it fills in `${CLAUDE_PLUGIN_ROOT}`, and whether it shows the skill's folder
   - whether `shared/` and `scripts/` stay beside `skills/`
   - whether it cuts large skills (the largest is `pw-github-api`: 32,125 bytes, 850 lines)
   - which instruction files it reads, and whether it follows imports
   - what it allows by default, and what it does with a question in an unattended run
3. **Prove it with real runs** of `pw-work-item`, `pw-development` and `pw-code-review`. A skill that loads is not evidence that its workflow works.

Then add the tool to the README's support table, with install and update steps, and to the check in the maintainers' release guide.

## Alternatives considered

- **A size limit for skill files, checked in CI.** Rejected (#86, closed). OpenCode cuts a tool result at 50 KiB or 2,000 lines by default, and the largest skill is well below both. Antigravity, which is not supported, limits preloaded skills to 24,000 bytes. For skills opened on demand, each file read returns at most 800 lines or 46,080 bytes, and `pw-github-api` (850 lines) and `pw-gitea-api` (807) are over the line limit. Look again if a skill nears OpenCode's limit: nothing checks it.
- **Checking network and git access before a skill starts.** Rejected (#84). Both tools allow commands to reach the network by default, and a host check needed an API operation that no host skill has. The skills check only for the token.
- **A CI job that runs OpenCode.** Rejected (#87). `.ci/validate-frontmatter.ts` already checks the folder name, and that each skill has a description, without which OpenCode does not offer it to the model. The check also accepts `when_to_use` alone, which OpenCode does not use; no skill relies on that. A pinned OpenCode version cannot warn about newer ones. The release guide asks for a real installation instead.
- **Passing a model on each OpenCode dispatch.** Rejected (#88). See [cost controls § Alternatives considered](cost-controls.md#alternatives-considered).
- **A JavaScript plugin for OpenCode.** Rejected (#87). The `skills` setting does everything the workflows need.
- **Each skill naming the configuration folders itself.** Rejected (#105). The rule is in one module, and smoke test check 10 keeps both folder names out of the other skills and shared files, except `pw-init`.
- **Each sub-agent finding the configuration folder.** Rejected (#105). A git worktree has no ignored or untracked files, so the folder may be missing there.
- **A full path to the folder in generated files.** Rejected (#105). It would commit one machine's path.
- **A guided move of the configuration folder in `pw-init`.** Rejected (#106). The move is optional and happens once per project, and a few documented steps cover it.

## Verification status

This is what the work items (`#`) and their merge requests (`!`) record before the release. No full workflow has yet run against a real repository host; #92 covers that. Claude Code runs used 2.1.358, and OpenCode runs used 2.7.0.

| Area | Recorded |
|------|----------|
| Approach | About 40 scripted checks and 21 OpenCode runs with a small local model (gpt-oss 20B), in clean containers, before implementation (claude-code#3) |
| Plugin root | On OpenCode the variable stays as text and full paths open. The small model found the files in 2 of 4 runs with the fallback text (#82) |
| Waiting and dispatch | On both tools, a question was held for its answer, a sub-agent result arrived before the next step, and a 285-second pipeline wait ran as one command (!82). Against a stand-in GitLab, with the merge or close coming after one 540-second review wait with no change, `pw-development` on OpenCode (`claude-sonnet-5.5`) kept waiting and cleaned up in 6 of 6 runs, and in 1 run with two such waits. One `pw-development` run on Claude Code and one `pw-code-review` run on OpenCode also kept waiting. Longer waits were not tried, and some sessions weighed stopping. With an earlier draft of the rule, which did not say that a wait without a budget has no limit, 2 of 6 ended their turn after the first wait (#96) |
| Unattended approval | On OpenCode, 1 of 4 small-model runs reached a refused question and stopped; the other 3 skipped the skill or its steps (#83). One `claude-sonnet-5.5` run of `development` ended with `Approval missing:` and changed nothing (!82). Neither is proof |
| Token loading | The environment and the file both load the right token (#84) |
| Upgrade | On Claude Code, `pw-init` update mode moved a 1.9.0 project to the new names, changed nothing when declined, and `pw-code-review` skipped a merge request that 1.9.0 had reviewed (!84). After the release, on Claude Code 2.1.358 (`sonnet`), upgrades of 1.9.0 projects replaced the guide block, kept the user's lines and renamed an old command in one, quoted the dropped lines, asked about an edited plugin line and the two removed-skill lines, changed nothing when declined, and said that `PRD-MANIFEST.md` can be deleted where it was a placeholder or `SPEC-MANIFEST.md` was filled in. With an unfilled template as `SPEC-MANIFEST.md`, it said to copy the values over first (#98) |
| Skill names | On OpenCode, another source's `code-review` and the plugin's `pw-` skills were all listed (!84) |
| Sub-agent models | `pw-development` on OpenCode against a fake GitLab: nothing set, `general` set, `pw-code-exploration` set (5 of 5) and a missing model all behaved as designed (#88) |
| Installation | On OpenCode, following the README from an empty home folder listed all 11 skills, and a newer tag was picked up (!85) |
| Configuration folder | On Claude Code (`claude-sonnet-5-6`), against a stand-in GitLab: each folder, both, neither, update mode and a sub-agent in a worktree behaved as designed, the last two before the rule's wording was tightened. On OpenCode (free models), `pw-work-item` used each folder and both; with no configuration, 1 of 2 runs on `big-pickle` went on anyway. The rule was then tightened, and the later changes to it were run on Claude Code only (#105). A new setup wrote to `.project-workflows/` and `pw-work-item` then used it, on Claude Code and on OpenCode (`iceman-free`). The question about a guide that names another folder, and a replaced configuration keeping its folder, were run on Claude Code only (#115) |
| Instruction files | `pw-init` on Claude Code placed the block for each project layout, and Claude Code loaded it (!86). On OpenCode, `AGENTS.md` wins, and `.claude/CLAUDE.md` and `@` imports are not read (#90) |

Each release after 2.0.0 repeats the OpenCode installation check in the maintainers' release guide. It lists skills with `/skills`, because a search in the `@` list returns at most 10.

## References

Checked 2026-12-30. OpenCode 2.7.0 was the latest release on that date. Source links are for 2.7.0 and are used where the documentation does not cover the detail.

### Claude Code

| Statement | Source |
|-----------|--------|
| Fills in `${CLAUDE_PLUGIN_ROOT}` in plugin skills | [skills#available-string-substitutions](https://code.claude.com/docs/en/skills#available-string-substitutions), [plugins/manifest-reference#environment-variables](https://code.claude.com/docs/en/plugins/manifest-reference#environment-variables) |
| Matches a permission rule against the command text; a skill's pre-approval ends at the next message | [permissions#bash-rule-limits](https://code.claude.com/docs/en/permissions#bash-rule-limits), [skills#pre-approve-tools-for-a-skill](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill) |
| Uses the plugin version to detect an update | [plugins/loading#versions-and-updates](https://code.claude.com/docs/en/plugins/loading#versions-and-updates) |
| Starts sub-agents in the background by default | [sub-agents#run-subagents-in-foreground-or-background](https://code.claude.com/docs/en/sub-agents#run-subagents-in-foreground-or-background) |
| Command time limits, and background work in `-p` runs | [tools-reference#timeout-and-output-limits](https://code.claude.com/docs/en/tools-reference#timeout-and-output-limits), [headless#background-tasks-at-exit](https://code.claude.com/docs/en/headless#background-tasks-at-exit) |
| Commands can use the network unless sandboxing is turned on | [sandboxing](https://code.claude.com/docs/en/sandboxing) |
| When it reads `AGENTS.md`, and `@` imports | [memory#agents-md](https://code.claude.com/docs/en/memory#agents-md), [memory#import-additional-files](https://code.claude.com/docs/en/memory#import-additional-files) |
| `/loop` | [scheduled-tasks#run-a-prompt-repeatedly-with-loop](https://code.claude.com/docs/en/scheduled-tasks#run-a-prompt-repeatedly-with-/loop) |

### OpenCode

| Statement | Source |
|-----------|--------|
| A skill's ID comes from its folder, and a later source wins | [skills#ids](https://opencode.ai/docs/skills/#ids), [skills#precedence](https://opencode.ai/docs/skills/#precedence) |
| The `skills` setting, its path rules, and how a skill is loaded | [skills#sources](https://opencode.ai/docs/skills/#sources), [skills#loading](https://opencode.ai/docs/skills/#loading) |
| Gives the skill's base directory | [skills#loading](https://opencode.ai/docs/skills/#loading), [`skill.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/skill.ts) |
| `subagent` runs in the background and restricts `model` | [agents#modes](https://opencode.ai/docs/agents/#modes), [`subagent.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/tool/plugin/subagent.ts) |
| Agent `model` and `mode`, and which config file wins | [agents#model](https://opencode.ai/docs/agents/#model), [agents#mode](https://opencode.ai/docs/agents/#mode), [config#locations](https://opencode.ai/docs/config/#locations) |
| The `question`, `shell`, `skill` and `automation` tools. The 600-second maximum, the move to the background and `/automation` are from the source | [tools](https://opencode.ai/docs/tools/), [`question.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/tool/plugin/question.ts), [`shell.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/tool/plugin/shell.ts), [`skill.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/tool/plugin/skill.ts), [`automation.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/tool/plugin/automation.ts) |
| Default permissions, and unattended runs | [permissions#defaults](https://opencode.ai/docs/permissions/#defaults), [cli/commands#run](https://opencode.ai/docs/cli/commands/#run), [`noninteractive.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/cli/src/run/noninteractive.ts) |
| Reads `CLAUDE.md` only where there is no `AGENTS.md` | [instructions#claudemd-fallback](https://opencode.ai/docs/instructions/#claudemd-fallback) |
| Cuts tool output at 50 KiB or 2,000 lines by default | [config#output](https://opencode.ai/docs/config/#output), [`tool-output.ts`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/tool-output.ts) |
| A search in the `@` list returns at most 10 | [`autocomplete.tsx`](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/tui/src/component/prompt/autocomplete.tsx) |

Observed on 2.7.0 only, not documented: `${CLAUDE_PLUGIN_ROOT}` stays as text (#82); `opencode run` does not turn an `@` mention into a skill and exits with `0` after a refusal (#87); `general` can start sub-agents (#88); `.claude/CLAUDE.md` is not read and `@` imports are not followed (#90).

### Other

| Statement | Source |
|-----------|--------|
| Antigravity's skill size limits | [skills#size-limits-and-token-budgets](https://antigravity.google/docs/skills#size-limits-and-token-budgets) |
| Exit codes `2` (Python, confirmed for a missing script by running it) and `127` (shell) | [Python `sys.exit`](https://docs.python.org/3/library/sys.html#sys.exit), [Bash exit status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html) |
