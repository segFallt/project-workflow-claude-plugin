# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0] - 2027-01-01

### Added

- Skills also find the project configuration in `.project-workflows/`, and use it when it holds a `PROJECT.md`. Existing projects in `.claude/project-config/` need no change (#105).
- Steps for [moving an existing project to `.project-workflows/`](https://github.com/segFallt/project-workflow-claude-plugin#moving-an-existing-project-to-project-workflows). The move is optional. If your project is moved, each person moves their own token file: `mv -n .claude/project-config/.env .project-workflows/.env` (#106).
- Comments posted by `pw-development` and `pw-code-review` now start with a label that shows which agent wrote them, Developer agent or Reviewer agent (#107).
- The README says what works when both skills and a person use one account (#108).
- A [review collaboration PRD](https://github.com/segFallt/project-workflow-claude-plugin/blob/main/docs/product/review-collaboration.md) describes how `pw-development`, `pw-code-review` and people review a change request together: who reacts to whom, what the agents leave alone and what differs between hosts (#119).
- A section of `PROJECT.md` can link to a file instead of holding the text. Skills open the file when a step needs it. Everyone on a project with such links needs plugin version 2.1.0 or later (#111).
- `pw-init` accepts the path of a document that you already have for a repository, architecture facts, API endpoints, the database schema, work item conventions or local development. `PROJECT.md` links to it, and setup leaves the document unchanged (#112).
- `pw-init` can split an existing `PROJECT.md` into a short manifest with files beside it: choose "Split PROJECT.md into files" in update mode, or accept the offer after an upgrade. It shows the result first, moves your text word for word, removes the worktree instructions, the Git Tags section and the spec locations that it no longer writes, but keeps facts that only they hold, and commits nothing. Everyone on the project then needs plugin version 2.1.0 or later (#113).

### Changed

- New projects get their configuration in `.project-workflows/`. Everyone on such a project needs plugin version 2.1.0 or later. Projects that already have a configuration keep their folder. `pw-init` names any files left in `.claude/project-config/` that will not be read, and asks before it changes a guide that names another folder (#115).
- `pw-code-review` now posts the review summary after the inline comments, thread replies and resolved threads (#107).
- On Gitea, the review that carries inline comments now has an empty body (#107).
- `pw-code-review` summaries now state the verdict as "✅ Approve" or "❌ Request changes", not as an approval (#110).
- The README and the message about a missing review token now say that a shared account may be unable to approve, and that an approval by the author's account does not replace a second person's (#110).
- `pw-development` and `pw-code-review` decide by role marker, not by account, which comments they react to (#108).
- With separate accounts, a person's comment on a session's account now counts (#108).
- System notes of GitLab and approvals without text no longer end a wait, including the note that a review was requested (#108).
- On GitLab and Gitea, a thread that a session resolves itself can end its wait once (#108).
- Two reviewer sessions on different accounts no longer react to each other's comments (#108).
- An edited title or description no longer starts another review (#108).
- Each open change request reviewed by an older version is reviewed once more (#108).
- On a change request started with an older version, earlier replies of `pw-development` have no marker and count once as a person's comments (#108).
- After the update, a saved wait can end once with nothing new. A rejected token is now reported after three polls (#108).
- On GitHub and Gitea, `pw-code-review` now leaves out draft reviews. On GitHub, it also gets the texts of reviews along with the review threads (#109).
- On Gitea, `pw-code-review` withdraws its approval by submitting a review that requests changes instead of dismissing one. If branch protection blocks on rejected reviews, the pull request cannot be merged until that account approves (#117).
- A token that cannot read its own account, such as a Gitea token without `read:user`, no longer withdraws an approval, and `pw-code-review` says so (#117).
- `pw-init` writes to `PROJECT.md` only what skills use: the worktrees base directory without instructions, no Git Tags section, and no spec locations, which are now only in `SPEC-MANIFEST.md`. Existing files stay valid, and `pw-init` removes these parts only when you accept the split (#120, #113).
- The instructions for linking sibling repositories in a worktree, and for what parallel sessions share, are now part of the plugin's worktree setup instead of each project's `PROJECT.md` (#120).
- `pw-init` sets up `PROJECT.md` as a short manifest: the details go to files beside it, and a table at the top says when to read each one. Projects that are already set up keep their layout unless you choose to split it (#112).
- The guide in `CLAUDE.md` or `AGENTS.md` points to `PROJECT.md` instead of listing the configuration files. When `pw-init` writes it into a project whose `PROJECT.md` has no table, it adds the table in the same change, also in an upgrade from before 2.0.0 (#112).

### Fixed

- Sub-agents read the same configuration as the skill that starts them, also in a git worktree that has no copy of it (#105).
- On Gitea, reading the comments of a long pull request no longer loops forever: general comments and each review's comments are read with a single request (#78).
- `pw-code-review` now finishes a review when the host refuses the approval: it tells you that the review passed, that the host refused, and that another account has to approve if your project requires it (#110).
- `pw-code-review` now retries a failed approval once, tells you if the approval is still missing, and on GitLab counts an approval already given as approved (#110).
- `pw-code-review` now checks a merge or pull request against the issues that its description names but does not close, such as "Part of #12", and judges only the acceptance criteria relevant to it. A review can now repeat parts of any issue that its token may read; limit this through the rights of the review token (without one, the general token is used) (#121).
- The page loop of the GitLab, GitHub and Gitea skills reads every entry in `bash`, `dash` and `zsh`, also when an entry has a line break, and stops with an error when the host answers with anything other than a list (#122).
- Saved state, and the name and email for commits, are read correctly in `dash` and `zsh` when the text has a line break (#122).
- On a shared account, review findings and replies are no longer ignored (#108).
- A comment written while a session works on a round is no longer lost (#108).
- A resolved thread now ends a wait on Gitea, and on GitLab also when the same account resolved it (#108).
- A person's unsubmitted draft review no longer counts (#108).
- The reviewer's own summary no longer starts another review (#108).
- A review that the first sweep starts for an already reviewed change request is now a re-review: it reads the comments and follows up its threads. On GitHub and Gitea, a re-review also gets the general comments (#108).
- `pw-development` no longer resolves a thread that got a new comment during the fix (#108).
- On GitHub and Gitea, `pw-development` now presents general comments and the texts of submitted reviews as feedback, and answers them with a comment that links to the request. Unfinished (draft) reviews are ignored (#109).
- On every host, feedback that was not handled before a session ended is presented again when the session is resumed (#109).
- When a review requests changes, `pw-code-review` withdraws only the approval of its own account. On GitHub it could dismiss another person's approval (#117).
- On Gitea, `pw-code-review` can withdraw its approval without repository administration rights (#117).
- `pw-code-review` resolves and replies only in review threads that a reviewer agent started, so a person's question is no longer marked as settled (#118).
- The Gitea reference groups inline comments into threads as the server version does, and says to resolve the first comment of a thread (#118).
- `pw-development`, the testing skills and their sub-agents now look for lint, test and build commands, testing conventions and the container registry login in the `PROJECT.md` sections that hold them (#114).
- `pw-development` now sends its sub-agents to the worktree it created, including the one that writes tests (#114). The one that drafts documents can still write to the main checkout (#130).
- `pw-development`, `pw-code-review` and `pw-init` now keep saved state in `.state-tracking/` in the project root, the folder in which the session was started. State that an earlier version saved in a repository below the project root is not found after the update, and the run starts without it (#114).

### Security

- `pw-init` now makes git ignore the access token file before it writes your token. In an existing project, update mode offers to add a missing rule, and it warns you when git already tracks the file (#104).

### Known issues

- On both tools, `pw-development` often does not show you that the merge request is ready, although it records that commit as reported. Before you tell it to merge, check on the merge request page that the head commit is the one you reviewed: the skill may otherwise merge a commit it never showed you (#97).

## [2.0.2] - 2026-12-30

### Fixed

- `pw-init` upgrades replace the plugin's guide in `CLAUDE.md` or `AGENTS.md` with the current text, keeping your own lines, instead of renaming inside it. It asks before changing a line about `issue-creation` or `testing-prd` that would become contradictory, and says when `PRD-MANIFEST.md` can be deleted (#98).

### Known issues

- On both tools, `pw-development` often does not show you that the merge request is ready, although it records that commit as reported. Before you tell it to merge, check on the merge request page that the head commit is the one you reviewed: the skill may otherwise merge a commit it never showed you (#97).

## [2.0.1] - 2026-12-30

### Changed

- `pw-development` cleans up a merge request closed without a merge without asking first.
- The README says when a message sent during a wait is read.
- `pw-development` keeps the worktree and its state file, and tells you the path, when git refuses to remove the worktree.
- To switch an existing install to the GitHub address, run `claude plugin marketplace remove project-workflows-marketplace`, which also uninstalls the plugin and deletes its saved options, then follow the installation steps again.

### Fixed

- `pw-testing-static` and `pw-testing-spec` report a missing or stuck pipeline after 20 minutes of waiting.
- `pw-development` and the other waiting skills keep waiting for CI and review activity in the same turn, and set no limit of their own on a wait without a budget, so on OpenCode V2 `pw-development` now cleans up after the merge (#95, #96).
- Links and commands in the README and changelog point at GitHub instead of an internal host.
- The README's update steps work whichever address the plugin was installed from, and no longer say that updates happen automatically.
- A GitHub release is published when a version tag is pushed to GitHub. Before, a pushed tag was left without a release.

### Removed

- The maintainers' release guide and the README section that linked to it.

### Known issues

- On both tools, `pw-development` often does not show you that the merge request is ready, although it records that commit as reported. Before you tell it to merge, check on the merge request page that the head commit is the one you reviewed: the skill may otherwise merge a commit it never showed you (#97).

## [2.0.0] - 2026-12-30

This release renames every skill and adds support for OpenCode V2. To install it on OpenCode, follow [the README's OpenCode V2 section](https://github.com/segFallt/project-workflow-claude-plugin/blob/main/README.md#opencode-v2).

### Upgrading from 1.9.0

1. Update the plugin, then restart Claude Code. If you added the marketplace from a cloned folder, first check out `v2.0.0` in that folder (`git fetch --tags && git checkout v2.0.0`).

   ```bash
   claude plugin marketplace update project-workflows-marketplace
   claude plugin update project-workflows@project-workflows-marketplace
   ```

   If you installed it with `--scope project`, add `--scope project` to the second command.

2. In each project, run `/project-workflows:pw-init` and choose update mode. It shows what it will change and asks first.
3. Change the old names in your own scripts, `/loop` commands and permission rules, for example `/project-workflows:code-review` to `/project-workflows:pw-code-review`. Scheduled commands with old names stop working.

| Old name | New name |
|----------|----------|
| `code-review` | `pw-code-review` |
| `development` | `pw-development` |
| `documentation` | `pw-documentation` |
| `gitea-api` | `pw-gitea-api` |
| `github-api` | `pw-github-api` |
| `gitlab-api` | `pw-gitlab-api` |
| `init` | `pw-init` |
| `plain-language` | `pw-plain-language` |
| `testing-spec` | `pw-testing-spec` |
| `testing-static` | `pw-testing-static` |
| `work-item` | `pw-work-item` |
| `issue-creation` (removed) | `pw-work-item` |
| `testing-prd` (removed) | `pw-testing-spec` |

### Added

- `shared/tool-mapping.md`: how Claude Code and OpenCode V2 perform each action the skills name (#83).
- CI fails when a skill's folder name and `name:` differ (#85).
- README instructions for installing, updating and running the plugin on OpenCode V2, with a table of supported tools (#87).
- A release guide step that checks the release candidate in OpenCode (#87).
- Requirements and design documents for multi-tool support: `docs/product/multi-tool-support.md` and `docs/design/multi-tool-support.md` (#91).
- OpenCode users can choose a sub-agent's model by role by defining an agent `pw-<role>` (#88).
- `pw-init` offers to move its instruction block to `AGENTS.md`, to add an `@AGENTS.md` import when Claude Code would skip that file, and to remove an extra copy of the block (#90).

### Changed

- **BREAKING:** all skills have a `pw-` prefix, for example `/project-workflows:pw-code-review`. The old names no longer work (#85).
- The config version (`pw-version`) is `1.7.0`. Run `pw-init` in update mode to move an existing project to the new names; it also lists names it leaves for you to change, including permission rules in `.claude/settings.json` (#85).
- The poll script reports "no change" with exit code `5` instead of `2` (#81).
- Sub-agents that write documents receive full paths to the plugin's taxonomy and templates (#82).
- A repository host token set in the environment takes priority over the credential file, which is now optional (#84).
- `pw-code-review` says at the start of the run when it falls back to the general token (#84).
- Skills and shared modules describe actions instead of naming Claude Code features (#83).
- Model tiering applies to Claude Code only (#83).
- `pw-init` no longer creates `PRD-MANIFEST.md`. It still offers to convert an existing one and never deletes it (#89).
- The `CLAUDE.md` block that `pw-init` writes lists `pw-work-item` and `pw-documentation` (#89).
- `pw-init` asks for feature categories, ID prefixes, spec sources, test methods and priorities when setting up `pw-testing-spec` (#89).
- `pw-init` and the documentation say that `PROJECT.md § Agent Model Tiering` applies to Claude Code only (#88).
- `pw-init` writes the block to `AGENTS.md` when the project has one, in setup and after update actions (#90).

### Removed

- **BREAKING:** the `issue-creation` skill. Use `pw-work-item`, which creates the item without first showing a draft for approval (#89).
- **BREAKING:** the `testing-prd` skill. Use `pw-testing-spec`, which still reads an existing `PRD-MANIFEST.md` when there is no `SPEC-MANIFEST.md` (#89).

### Fixed

- A wait no longer repeats without end when the poll script cannot run (missing file, no `python3`, Python error). The skill stops and shows the error (#81).
- Skills can find the plugin's files on agent tools that do not fill in `${CLAUDE_PLUGIN_ROOT}`, such as OpenCode (#82).
- A missing plugin file stops the run and reports the path that was tried (#82).
- An empty entry in the credential file no longer erases a token set in the environment (#84).
- Skills stop before making changes when no token is found, and name the variable and the file (#84).
- Identity lookup and branch push load the token in their own command, so a token kept only in the file works (#84).
- When no user can answer, a step that needs an answer or approval ends the run with `Approval missing:` instead of assuming approval (#83).
- A failed sub-agent is shown to the user and its step is not treated as done (#83).
- A timed `pw-code-review` run does not start a second sweep while an earlier one is still in progress (#83).
- A `SPEC-MANIFEST.md` that was never configured no longer hides a filled `PRD-MANIFEST.md` (#89).
- A project with only `.claude/CLAUDE.md` no longer gets a second instruction file (#90).

### Known issues

- On OpenCode V2, `pw-development` can stop before the merge request is merged, so it does not clean up. After the merge, run `pw-development` on the same issue again and choose to resume: it then removes the worktree and state file (#95).
- On both tools, `pw-development` can start waiting for the merge without telling you that the merge request is ready (#95).

## [1.9.0] - 2026-10-08

Cost controls for skill execution (#67). Sub-agents run on a model tier chosen per role, waiting on CI and review activity no longer spends a model turn per poll, and coordinators read only the host-API sections they need.

**Upgrading:** the config-structure version (`pw-version`) is now `1.6.0`. Run `/project-workflows:init` in update mode to migrate existing `.claude/project-config/` files; it adds the optional `## Agent Model Tiering` section to `PROJECT.md` as a not-configured stub. The poll script needs `python3` (standard library only). For unattended CI and review waits, add `Bash(python3 */scripts/poll-until-change.py *)` to `permissions.allow` in your settings, because a skill's own pre-approval lasts only for the turn that invokes it.

### Added

- Optional `PROJECT.md § Agent Model Tiering` section for per-project overrides of sub-agent model tiers, with the plugin defaults in `shared/model-tiering.md`. `init` asks about it in Step 6 (#69).
- Sub-agent dispatches pass a model resolved per `shared/model-tiering.md`. Read-heavy sub-agents (code-exploration, doc-authoring, test-writing) default to `sonnet`; code-writing and review keep the session model. Plugin defaults never go above the session model. `PROJECT.md § Agent Model Tiering` overrides are used as written, and `CLAUDE_CODE_SUBAGENT_MODEL`, when set, takes precedence over the defaults. The coordinator never picks a model ad hoc (#70).
- Bundled `scripts/poll-until-change.py`. CI and review waits in `development`, `code-review` and the testing skills now run in model-free foreground chunks (at most one model turn per 540 s chunk) and wake only when the pipeline or review activity changes (#73).
- `python3` prerequisite and a documented `permissions.allow` rule for unattended poll loops (#73).
- `LIST_ISSUE_COMMENTS` operation in the GitLab, GitHub and Gitea API references (#71).
- Smoke-test checks that the host-API section and operation anchors used by `shared/api-dispatch.md` exist, and that bundled Python scripts compile and pass their unit tests (#71, #73).
- Cost-controls PRD (`docs/product/cost-controls.md`) and SDD (`docs/design/cost-controls.md`) (#74).
- Cost-eval runner under `.ci/evals/cost` (not shipped; #68), with `api-dispatch` lookup, default-tier exploration, merge-probe and explicit-merge scenarios (blocked on post-#73 plugins, see #79), a per-sub-agent model column, `--ci-delay` and `--strict-mcp-config` (#70, #71, #73, #75, #76).

### Changed

- Coordinators read only the host-API sections they need through `shared/api-dispatch.md` (by path, with a fence-aware extractor) instead of loading the whole host-API skill. The host-API skills stay directly invocable (#71).
- Config-structure version (`pw-version`) is now `1.6.0`; `init` update mode migrates older configs in one pass (#69).
- Pushes define `PUSH_URL` in the same command as `git push` (#73).

### Fixed

- `development` no longer offers to merge its change request or treats a generic go-ahead as consent. It reports the CR as ready for a maintainer, and merges only on an explicit user instruction, at the head SHA it reported (#76). While it waits for review activity, such an instruction is seen when the current wait chunk returns, up to about 540 s later (#79).
- `init` Step 6 no longer passes more than four options to one `AskUserQuestion` question (#69).
- The `code-review` `/loop` example uses the namespaced skill name (#73).

## [1.8.1] - 2026-08-11

### Changed

- The `plain-language` skill is now model-invocable: removed `disable-model-invocation: true` from `skills/plain-language/SKILL.md` so the model applies the guidance when generating user-facing prose (issue descriptions, MR bodies, docs). It was the only skill in the plugin carrying the flag. The skill stays a passive reference and remains directly user-invocable (#56).

## [1.8.0] - 2026-08-09

### Changed

- `.ci/smoke-test.sh` now resolves `./templates/`, `./references/`, and `../../shared/` pointers in `SKILL.md` files — not only `./sub-agents/` — and fails CI on any dangling relocation link (targets must exist and be non-empty), closing the pointer-validation gap ahead of the progressive-disclosure retrofits (#53).
- Retrofitted the `init` skill for progressive disclosure: `skills/init/SKILL.md` slimmed from 848 to ~344 lines by relocating on-demand detail behind pointers — the emittable PROJECT.md skeleton to `skills/init/templates/PROJECT.md` (reshaped from the former unread reference; generated PROJECT.md is byte-identical), plus `skills/init/references/{section-templates,claude-md-block,update-mode,file-generation-rules,project-md-reference}.md`. No behavioural change to init or the files it generates (#50).
- Retrofitted the `development` skill for progressive disclosure: `skills/development/SKILL.md` slimmed from 498 to ~355 lines by relocating its four output templates to `skills/development/templates/{design-document,cr-description,pipeline-status,review-feedback-report}.md` (loaded at the emitting phase) and the Error Handling matrix to `skills/development/references/error-handling.md`, with an `Output Templates` index alongside the Sub-Agent Reference. No behavioural change (#51).
- Retrofitted the moderate coordinators for progressive disclosure: `code-review` Comment Formatting → `skills/code-review/templates/comment-formatting.md` (Severity & Decision Framework kept inline); `testing-spec` Phase 0 Steps 0b–0c spec-extraction procedure → `skills/testing-spec/references/spec-generation.md`; `testing-static` Test Cycle Summary → `shared/testing-templates.md` (co-located with the other testing output templates). No behavioural change (#52).

## [1.7.0] - 2026-08-08

### Added

- New `work-item` skill: unifies issue **creation** (from a description) and **refinement** of existing work items toward "ready" over one shared, requirements-aware quality engine (#47).
- Shared quality-engine modules consumed by `work-item`: `shared/requirements-context.md` (requirements grounding + bidirectional cross-check), `shared/work-item-quality-lens.md` (critique taxonomy + triage-and-escalate + output shaping), and `shared/work-item-templates.md` (Bug/Feature/Task body templates + refine summary-comment template) (#47).
- `UPDATE_ISSUE` and `LIST_ISSUES` operations documented in the `gitlab-api`, `github-api`, and `gitea-api` reference skills (#47).
- New canonical `## Work Item Conventions` section in `PROJECT.md` (Hierarchy & Typing / Lifecycle & Status / Comment & Body Conventions), with an `init` interview step and Update-Mode support (#47).

### Changed

- Config-structure `pw-version` bumped `1.4.0` → `1.5.0` (adds the `## Work Item Conventions` section); `init` U3 gains the `1.4.0` → `1.5.0` migration path (#47).
- README skill count updated 12 → 13 (#47).

### Deprecated

- `issue-creation` is superseded by `work-item`. It remains **functional this release** and is scheduled for **removal in a later major version** (#47).

## [1.6.0] - 2026-08-07

### Added

- Shared, severity-graded engineering standards as a single optional project-config artifact — **`STANDARDS.md`** (supersedes `REVIEW-CRITERIA.md`), consumed as a first-class input by `issue-creation`, `development`, and `code-review` (feature #40). One merged file carries a `## Universal Principles` section plus one `## {repo}` section per repo, all on a normalized `Category | What to check | Severity` schema. The `Severity` column is read **only by `code-review`, as a floor** — a rule-mapped finding takes its row's severity as a floor the reviewer may escalate but never silently downgrade below; `issue-creation` and `development` apply every row and ignore `Severity`. The template is seeded with the 8 Universal rows (each assigned a severity floor), fixes the long-standing `SOLID` "principals" typo, and is the single source `init` reads at generation time. A `.ci/smoke-test.sh` structural check guards the template's required headings/columns, closing the `skills/init/templates/*` CI blind spot (#41).

### Changed

- `code-review` now consumes `STANDARDS.md` as an **optional** input: its rows are first-class checks in every review, each rule-mapped finding taking the row's `Severity` as a floor (escalate-only). The file is no longer required — when absent, review still runs (no hard-block) using the built-in Severity & Decision Framework. The findings/verdict schema and the `critical`/`warning` ⇒ `request_changes` decision rule are unchanged (#42).
- `issue-creation` and `development` now **actively apply** the `STANDARDS.md` principles rather than merely referencing them — factored into the drafted design (Proposed Approach / Approach), the implementation requirements (Technical Notes / design document), and seeded acceptance criteria; both consider every row and ignore `Severity`. The generic duplicated `## Constraints` bullets that mirrored these standards were consolidated to a single pointer at `STANDARDS.md` (all task-specific constraints preserved inline), skipping gracefully when the file is absent (#43).
- The `code-review` Summary Comment checklist is now **dynamic**: a single rolled-up "linked-issue acceptance criteria addressed" line (omitted when there is no linked issue) plus one row per `STANDARDS.md` category (Universal + per-repo), driven by the sub-agent's per-category output. The fixed-key checklist object and the hardcoded markdown list were converted in lockstep; a minimal built-in category set is used when `STANDARDS.md` is absent (#44).
- `init` now generates `STANDARDS.md` by **reading its template** (single source) instead of emitting an inline table — matching how `TEST-MATRIX.md` / `PRD-MANIFEST.md` / `SPEC-MANIFEST.md` are generated — with an interactive step to add or remove Universal principles. All `REVIEW-CRITERIA.md` reference sites across `init` were updated, and the config-structure `pw-version` was bumped `1.3.0` → `1.4.0` in lockstep across every generation stamp and stamped template. Update Mode migrates a legacy `REVIEW-CRITERIA.md` → `STANDARDS.md` on the new schema (renaming the file, carrying content across with severity floors, fixing the typo) so already-initialized projects don't lose their criteria after `code-review` switched to reading `STANDARDS.md` (#45).

## [1.5.0] - 2026-08-06

### Added

- New `plain-language` guidance skill (`/project-workflows:plain-language`). A user-invoked passive reference (`disable-model-invocation: true`) that steers generated prose and formatting away from patterns commonly read as LLM-written — filler vocabulary, negative parallelism, rule-of-three, over-bolding, em-dash and Title Case overuse. Documented in the README skills table (#27). The skills-count line and any `plugin.json` bump are reconciled once at release (see #37).
- `shared/documentation-taxonomy.md` — canonical, project-agnostic reference for the documentation framework (epic #28): the BRD/PRD/SDD/TSD taxonomy, the `lite`/`standard`/`full` profiles (default `standard`), and the per-change escalation matrix, each defined once as the single source of truth read by the doc-authoring sub-agent (R2), `init` profile storage (R6), and the author decision guide (R8). Foundation only — no logic (#29).
- Documentation-framework assets under `skills/documentation/` (epic #28): project-agnostic BRD/PRD/SDD/TSD templates with fill-in markers (the PRD carries a Gherkin acceptance-criteria section), a "Which Document, When" decision guide (the author-facing form of R1's escalation matrix), and a Gherkin authoring guide. Example scenarios validate against the `@cucumber/gherkin` parser. Ships with a concise `documentation` skill entry (`skills/documentation/SKILL.md`) so the skill directory is self-consistent; the full coordinator + shared doc-authoring sub-agent are wired in R2/#30. Consumed by that sub-agent (#36).
- `shared/sub-agents/doc-authoring.md` — the single owner of document sizing and authoring (epic #28): reads R1's escalation matrix, decides which docs a change needs (profile ceiling + significance floor), drafts them from the R8 templates, and writes the PRD's Gherkin acceptance criteria. Dispatched via the Agent tool by the `documentation` skill (whose `SKILL.md` is expanded into a full coordinator here) and, later, by `development` (R3/#31). Sizing/authoring logic lives only in the sub-agent — coordinators dispatch it rather than restating the matrix (#30).
- New `testing-spec` skill and the `SPEC-MANIFEST.md` schema it owns (epic #28). Generates and runs integration checks from specifications — PRDs, issues, and Gherkin `.feature` acceptance criteria — with per-check traceability to the originating scenario. `SPEC-MANIFEST.md` generalizes `PRD-MANIFEST.md` (spec sources incl. `.feature` globs, a Gherkin extraction shape, test-ID prefixes, priorities, dedup); the template file is authored by `init` in R6/#34. Gherkin parsing is optional — a Bun/Node-runnable parser/linter is used if present, else a documented inline Given/When/Then fallback, never a hard dependency. Migration-safe: falls back to a legacy `PRD-MANIFEST.md` with a one-time "consider migrating" notice and never mutates config. `testing-static` is untouched; `testing-prd` remains functional (deprecated in R7/#35) (#32).

### Changed

- Behaviour-preserving token-efficiency compaction of the skills this epic touched (epic #28): de-duplicated verified prose so each directive/step/rule is stated once and referenced. `development` factors a single Loop-exit-directive and State-reconcile block shared by Phases 5–6, collapses Sub-Agent Delegation to a reference table (incl. `doc-authoring`), drops the redundant User Interaction Points table (gates are canonical inline), and trims inline recoveries to the Error Handling table (550→497 lines). `code-review` single-sources the tracking-list-persistence, inline-comment, and activity-detection rules (297→289). The two near-identical review sub-agents now share a co-located `skills/code-review/sub-agents/_common.md` fragment, with `re-review.md` reduced to its delta (initial-review 84→28, re-review 106→58). `init` factors its repeated `<!-- not-configured -->` stanza to a single canonical marker and cross-references the required-headings list. No control-flow, output schema, check, or generated-config output changed; the 6 review keys, loop exit semantics, and 14 required headings are preserved (#38).
- Retrofitted `issue-creation`'s Bug/Feature/Task templates for Gherkin acceptance criteria (epic #28): each `## Acceptance Criteria` section now holds a `gherkin` fenced block with declarative `Scenario`/`Given`/`When`/`Then` for **behavioural** criteria (example blocks validated with `@cucumber/gherkin`), while process gates (existing tests pass, regression/unit/integration tests, docs, lint) move to a `### Definition of Done` checklist — no gate dropped. Only behaviour becomes Gherkin (#33).
- Retrofitted `development` to delegate documentation and consume Gherkin acceptance criteria (epic #28): the hardwired `## Requirements Documentation` change-type table is replaced by a single dispatch to the shared `doc-authoring` sub-agent (no doc-sizing logic duplicated); the Phase-2 Design Document is reframed as an issue-scoped implementation planner that **links to** any persisted framework SDD/TSD the sub-agent authors rather than duplicating it; and Gherkin acceptance criteria are consumed at the three correct layers — the orchestrator's test-case derivation (Given/When/Then → the cases passed to the test-writing sub-agent, which itself never parses Gherkin), the Design Document Testing Strategy, and the CR "acceptance criteria met" checklist — with source-scenario traceability. `code-review` is unchanged (#31).
- Retrofitted the `init` skill for the documentation framework (epic #28): registers a `### Documentation Profile`, `### Docs Root`, and `### Spec Sources` as `###` subsections under `PROJECT.md § Design Documentation` (no new `##` heading, so the required-headings list and `TEST-MATRIX` S-3 are unchanged); scaffolds the spec/design subtree under the existing `docs/` root without clobbering current content; authors the new `SPEC-MANIFEST.md` template (to R4's schema) and wires `testing-spec`, retaining the `PRD-MANIFEST.md` template as a legacy fallback; and adds a **user-confirmed** (never automatic) `PRD-MANIFEST → SPEC-MANIFEST` migration in Update Mode. The `pw-version` config-structure scheme is reconciled to `1.3.0` across every stamp site and stamped template, with Update-Mode migration from `1.0.0`/`1.0.1`/`1.2.0` → `1.3.0`; `pw-version` is documented as decoupled from the plugin's release version (#34).
- `code-review` skill now replies to the existing review thread for a **persisting** finding on re-review (via `REPLY_TO_CR_THREAD`) instead of opening a duplicate inline comment each round — completing the reply half of #18. Documented fallbacks (never error): a new inline comment when the line has moved and the finding no longer maps to a prior thread, or when the host lacks a threaded-reply endpoint (Gitea below 1.27). Reply/resolve are gated on host **and** Gitea version (reply ≥ 1.27, resolve ≥ 1.26); the existing resolve-on-fix behaviour is unchanged. The re-review sub-agent now emits a `threads_to_reply` mapping (#26).

### Deprecated

- `testing-prd` is deprecated in favour of `testing-spec` (epic #28). A header notice in `skills/testing-prd/SKILL.md` and its frontmatter description now point to `testing-spec`; the skill remains fully functional this release and is scheduled for removal in the next major version. Migration is non-breaking — `testing-spec` reads the general `SPEC-MANIFEST.md` and falls back to the existing `PRD-MANIFEST.md` (#35).

### Fixed

- `development` skill no longer sets upstream tracking on the first push. `shared/worktree-setup.md` and `skills/development/SKILL.md` Phase 4 now push with `git push "$PUSH_URL" {branch_name}` (no `-u`); passing the token-bearing push URL to `--set-upstream` persisted the PAT in plaintext in `.git/config` (`branch.<name>.remote`), contradicting the directive's own no-credential-persistence contract (#23). The safe named-remote example in `skills/init/templates/PROJECT.md` is unaffected.
- `gitea-api` skill now documents the real PR-review-comment endpoints instead of declaring them unsupported: §24 `REPLY_TO_CR_THREAD` uses `/pulls/{index}/comments/{id}/replies` (Gitea 1.27+), §10 `RESOLVE_CR_THREAD` uses `/pulls/comments/{id}/resolve` + `/unresolve` (1.26+), and §6 `UNAPPROVE_CR` uses `/reviews/{id}/dismissals` (1.24+) as the primary path. Each carries a minimum-version guard with a 404 fallback. §11/§25 field lists add `resolver`, `pull_request_review_id`, and the read-side `position`/`original_position` (vs create-side `new_position`/`old_position`); the §25 threading note is corrected to state replies and resolution are supported. Unblocks threaded review replies for `development` and `code-review` on Gitea (#25).
- Replaced the stale, duplicated container-registry tag guidance in `testing-static` and `testing-prd` (which hard-coded `:latest` as the main-branch tip) with a single project-agnostic `shared/testing-container-registry.md`. Both skills now reference it; the shared guidance defers the tag choice to the project's own `PROJECT.md` / release doc and cautions that `:latest` often tracks the last stable release, not the development tip (#22).

## [1.4.2] - 2026-04-21

### Changed

- Relocated runtime state directory from `.claude/project-state/` to `.state-tracking/` across `shared/state-tracking.md`, `skills/development/SKILL.md`, and `skills/code-review/SKILL.md` — pulls frequent agent writes out of `.claude/` which otherwise holds relatively static configuration data
- `init` skill Step 9 (Fresh Init) now registers `.state-tracking/` in `.gitignore` and creates the directory via `mkdir -p`; no longer registers `.claude/project-state/` (existing entries for the old path are left untouched)
- `init` skill Update Mode gitignore check updated to reference `.state-tracking/`
- `init` skill CLAUDE.md append block now includes a bullet documenting the state directory

## [1.4.1] - 2026-04-19

### Fixed

- fixed instructions for project-state tracking location for multi-repo projects

## [1.4.0] - 2026-04-19

### Added

- `shared/state-tracking.md` — new shared directive documenting the state persistence pattern: primary-repo path rule, branch-slug derivation (`/` → `-`), atomic-write bash pattern (`mktemp` + `mv -f`), Python 3 read pattern, stale-file detection (> 24h OR CR merged/closed when `cr.iid` present), corrupt-file handling (warn + delete + proceed fresh), and concurrency note
- `development` skill — Phase 1 now scans `project-state/development/*.json` to detect in-flight sessions by `issue.id`; prompts `resume / restart / cancel` for non-stale files and `delete / resume anyway / keep and cancel` for stale ones
- `development` skill — Phase 3 mid-phase recovery: if resuming with `phase=3`, checks worktree for commits after `created_at`; if found, skips to Phase 4; otherwise re-delegates implementation sub-agent using the stored design doc
- `development` skill — Phase 4 resume check: detects existing CR for the branch and jumps to Phase 5 if found
- `development` skill — state writes at: end of Phase 2 (design approved), end of Phase 4 (CR created), every Phase 5 and Phase 6 poll iteration, every `review_round` increment, every `skipped_items` append, every phase transition
- `development` skill — Phase 5 and Phase 6 loop directives now reconcile `loop.*`, `cr.*`, `worktrees`, and `skipped_items[]` from the state file at the top of each iteration (phase is never changed by mid-loop reconciliation)
- `development` skill — Phase 7 deletes the state file after worktree removal
- `code-review` skill — Phase 1 now hydrates `tracked_crs` from `tracking.json` on entry; reconciles each entry via `GET_CR`, dropping only `merged`/`closed` entries
- `code-review` skill — Phase 2 reads and writes `tracking.json` on every poll iteration; deletes the file when `tracked_crs` becomes empty
- `init` skill — Step 9 now idempotently ensures `.claude/project-state/` is present in the consuming project's `.gitignore`

## [1.3.1] - 2026-03-27

### Removed

- Removed `shared/memory-cache.md` and all memory-based config caching instructions from skill and sub-agent files (reverts !18). Config files are now always read directly from disk.

## [1.3.0] - 2026-03-27

### Added

- `shared/worktree-setup.md` — centralized directive for worktree creation, agent identity resolution (via `-c` flags), authenticated push (via `$PUSH_URL` variable), and cleanup. Replaces duplicated inline blocks.

### Changed

- code-review skill — inline comments now posted for `suggestion` findings (in addition to `critical` and `warning`). Every finding with a determinable file and line is posted inline; only `praise` remains summary-only.
- code-review skill Phase 2 — added re-review thread resolution: prior inline threads for fixed issues are resolved via `RESOLVE_CR_THREAD`; persisting/new issues get new inline comments.
- re-review sub-agent — output JSON now includes `threads_to_resolve` array for the orchestrator to resolve fixed inline threads.
- code-review skill — added `RESOLVE_CR_THREAD` to the operations used table.
- development skill Phase 3 — replaced ~60 lines of inline Worktree Identity & Remote Setup (GitLab/GitHub/Gitea blocks) with reference to `shared/worktree-setup.md`. Commit and push commands updated to use `-c` flags and `$PUSH_URL`.
- bug-fix sub-agent — now receives worktree path from orchestrator instead of creating its own. Orchestrator responsibilities documented.
- testing-static and testing-prd skills — updated bug-fix dispatch to create worktree per `shared/worktree-setup.md` before sub-agent dispatch and pass `{worktree_path}`.
- implementation and review-feedback sub-agents — added prohibition against `git config` and `git remote set-url`; use `-c` flags for identity.

### Fixed

- API reference skills (GitLab, GitHub, Gitea) — added Pagination section with host-specific loop patterns and pagination-required warnings on `GET_CR_DISCUSSIONS`, `GET_CR_COMMENTS`, and `GET_CR_DIFF` operations. Previously agents silently dropped results beyond the first page.
- development skill Phase 6 and code-review skill Phase 1/2 — added explicit pagination instructions when fetching discussions, comments, and diffs to prevent incomplete data
- development skill Phase 5 (CI monitoring) and Phase 6 (review feedback) — added explicit LOOP DIRECTIVE blocks that enumerate the only permitted exit conditions and require the agent to announce when and why it exits. Prevents silent loop termination.
- code-review skill Phase 2 (feedback monitoring) — added same LOOP DIRECTIVE pattern. Added `/loop` integration note to Phase 1 clarifying the handoff between `/loop` re-invocations and Phase 2 monitoring.
- Agent git operations no longer modify the project owner's `~/.gitconfig` or the main checkout's remote URLs. Identity and push authentication are now transient (shell variables and `-c` flags only).

## [1.2.1] - 2026-03-27

### Added

- `docs/troubleshooting/ralph-loop-hook-permission-denied.md` — troubleshooting guide for the ralph-loop stop hook "Permission denied" error (root cause, mitigation, and reinstall caveat)

## [1.2.0] - 2026-03-26

### Added

- `shared/memory-cache.md` — new shared file defining the memory-based caching protocol for all `.claude/project-config/` files. Specifies cache entry naming, entry format, read-through protocol (with `pw-version` stamp comparison for automatic invalidation), write protocol, graceful fallback, and per-skill caching table.
- Memory-cache read-through protocol applied in `shared/environment-setup.md` (for `PROJECT.md`), `skills/code-review/SKILL.md` (for `REVIEW-CRITERIA.md`), `skills/testing-static/SKILL.md` (for `TEST-MATRIX.md`), and `skills/testing-prd/SKILL.md` (for `TEST-MATRIX.md` and `PRD-MANIFEST.md`) — skills check project memory before reading config files from disk, skipping the full read on cache hits.
- Memory cache write instructions added to `skills/init/SKILL.md` — after generating or updating any config file, `init` immediately writes/overwrites the corresponding memory entry so subsequent invocations get an immediate cache hit.
- Memory-cache check instructions added to all 7 sub-agent prompt files (`code-exploration`, `bug-fix`, `implementation`, `review-feedback`, `test-writing`, `initial-review`, `re-review`) — sub-agents check project memory for `project-config-PROJECT` before reading it from disk.

## [1.1.0] - 2026-03-26

### Added

- `shared/environment-setup.md`, `shared/trunk-branch.md`, `shared/api-dispatch.md` — shared partials replacing duplicated environment-setup, trunk-branch, and API-dispatch blocks across all 5 action skills
- `shared/testing-error-handling.md`, `shared/testing-phases.md`, `shared/testing-templates.md` — shared partials replacing duplicated Phase 3/4 workflow, error-handling table, and Bug Report/CR Description templates across both testing skills
- `shared/sub-agents/code-exploration.md` — parameterized consolidation of `skills/development/sub-agents/code-exploration.md` and `skills/issue-creation/sub-agents/code-exploration.md`; `{purpose}` placeholder (`"design"` or `"issue-context"`) switches the output schema

### Changed

- All 5 action skills (`development`, `code-review`, `issue-creation`, `testing-static`, `testing-prd`) updated to reference shared partials via `Read ../../shared/{file}.md` instead of embedding duplicate content inline
- `skills/gitlab-api/SKILL.md`, `skills/github-api/SKILL.md`, `skills/gitea-api/SKILL.md` — redundant standalone endpoint code blocks removed from all operations (curl examples already contain the endpoint URL)

### Removed

- `skills/development/sub-agents/code-exploration.md` — replaced by `shared/sub-agents/code-exploration.md`
- `skills/issue-creation/sub-agents/code-exploration.md` — replaced by `shared/sub-agents/code-exploration.md`

### Fixed

- GitHub Release creation now works correctly after auto-tag pushes: `auto-tag.yml` inlines the full release process (`gh release create`) directly after pushing the version tag, working around the GitHub Actions restriction that prevents `GITHUB_TOKEN` tag pushes from triggering downstream workflows. `release.yml` has been removed as it was unreachable via the normal release path and risked creating duplicate releases on manual tag pushes.

## [1.0.4] - 2026-03-26

### Added

- `docs/contributing/releasing.md` — new dedicated contributor guide covering prerequisites, Phase 1/2 bump workflow, MR-based release steps, and troubleshooting
- `development` skill — Phase 3 worktree setup now resolves the agent's git identity from the repository host API (`GET /user`) and sets `user.name` / `user.email` scoped to the worktree; remote URL is rewritten to embed the agent's token (`oauth2:<TOKEN>@<host>`) so `git push` authenticates without system credential helpers. Branches on host type (GitLab, GitHub, Gitea) with the correct auth header and API endpoint per host. Phase 4 and Phase 6 push steps updated to note that the authenticated remote is already configured.

### Changed

- Release workflow now uses CI-automated tag creation (`auto-tag` job on both GitLab CI and GitHub Actions) instead of `git push origin main --tags`; maintainers open a release MR and CI creates the tag on both hosts on merge
- `bump-version.sh` Phase 2 no longer creates a local git tag; printed instructions updated to reflect MR-first workflow
- `README.md` "Creating a release" section replaced with a pointer to `docs/contributing/releasing.md`

## [1.0.3] - 2026-03-25

### Changed

- Enforced correct token usage across all skills: `code-review` now explicitly uses `REVIEW_TOKEN_ENV_VAR` with `API_TOKEN_ENV_VAR` fallback; all `*-api` reference skills clarify token selection per calling skill; all action skills explicitly forbid use of project-owner credentials

## [1.0.2] - 2026-03-25

### Added

- Release jobs (GitLab CI and GitHub Actions) now build and upload a `project-workflows-vX.Y.Z.tar.gz` plugin archive as a downloadable release asset; GitLab uses the Generic Package Registry, GitHub uses `softprops/action-gh-release`
- New `smoke-test` CI job (GitLab and GitHub Actions) runs `.ci/smoke-test.sh` to verify structural integrity of all skill files, sub-agent files, and cross-references on every skill/shared file change
- `README.md` now documents how to update an installed plugin (both git-URL and pinned-version workflows)
- Both release pipelines now guard against empty release notes with an explicit file-size check after CHANGELOG extraction

### Changed

- `bump-version.sh` split into two phases: Phase 1 bumps `plugin.json` and prepends a CHANGELOG template (no commit); Phase 2 (`--commit <version>`) validates no unfilled placeholder lines remain before committing and tagging
- GitLab and GitHub release jobs now source release notes from `CHANGELOG.md` via `awk` (GitHub previously used auto-generated notes from PR titles)
- `bump-version.sh` version-reading logic extracted into a `read_plugin_version()` helper to eliminate duplication between phases

## [1.0.1] - 2026-03-25

### Added

- `init` skill now features an interactive interview mode — instead of copying template files full of placeholders, it walks the user through grouped question phases and generates populated config files from their answers
- `init` skill now supports **update mode** — re-running `/project-workflows:init` on an already-configured project shows a status dashboard and lets the user update individual sections, add new repositories, or configure skills they previously skipped
- `init` skill detects legacy (non-interactive) config files and offers to replace or update them
- Config files generated by the interactive init now include a `<!-- pw-version: 1.0.1 -->` stamp on the first line, enabling update mode detection and future template version migration

### Fixed

- Aligned env var names across all skills: renamed `REPO_API_TOKEN` → `API_TOKEN_ENV_VAR` and `REVIEW_API_TOKEN` → `REVIEW_TOKEN_ENV_VAR` so that `.env.example`, `init` skill validation, and all operational skill prerequisites use consistent names
- `init` Step 4 guidance now lists `REVIEW_TOKEN_ENV_VAR` alongside `API_TOKEN_ENV_VAR`
- `.env.example` comment for `REVIEW_TOKEN_ENV_VAR` now clarifies it is consumed by the `code-review` skill
- Fixed misleading "Installing a specific version" instructions in README that caused a `Marketplace file not found` error when using a relative local path; instructions now require an absolute path
- Fixed stale `§ Infrastructure` → `§ Local Development` cross-reference in `TEST-MATRIX.md` template
- Fixed stale `testing-2.md` → `testing-prd` skill name reference in `PRD-MANIFEST.md` template
- Removed inert `pw-version` stamps from `templates/PROJECT.md` and `templates/REVIEW-CRITERIA.md` (these templates are reference-only; stamps are only meaningful in generated config files)

## [1.0.0] - 2026-03-25

### Added

- `init` skill — scaffolds project configuration files (PROJECT.md, REVIEW-CRITERIA.md, TEST-MATRIX.md, PRD-MANIFEST.md, .env.example)
- `code-review` skill — reviews all open change requests across configured repositories using a coordinator + sub-agent pattern
- `development` skill — implements features, bug fixes, or tasks from issues via exploration, implementation, and review sub-agents
- `issue-creation` skill — creates well-structured issues from problem descriptions or feature requests
- `testing-prd` skill — runs integration tests generated dynamically from PRDs
- `testing-static` skill — runs integration tests using a static test matrix
- `gitlab-api` reference skill — GitLab REST API operations (MRs, issues, notes, branches)
- `github-api` reference skill — GitHub REST API operations (PRs, issues, reviews, branches)
- `gitea-api` reference skill — Gitea REST API operations (PRs, issues, comments, branches)
- `bug-fix` shared sub-agent — reusable bug-fix workflow
- GitLab CI pipeline — validates plugin structure and skill frontmatter on changes
- GitHub Actions workflow — mirrors GitLab CI validation for GitHub-hosted mirrors
