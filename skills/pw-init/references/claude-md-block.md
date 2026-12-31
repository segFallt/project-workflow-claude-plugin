## Project Workflows Configuration

Config directory: `<CONFIG_DIR>/`

When a task needs project facts, start with `PROJECT.md`. It is a short manifest, and the table at its top says which file to read when. Open only what the task needs. Do not load these files in every session, with an `@` import or with OpenCode's `instructions` setting. Put new details in the file that covers them, not in `PROJECT.md` or here.

### Available Skills

| Skill | Invocation |
|-------|------------|
| Init (onboarding & updates) | `pw-init` |
| Code Review | `pw-code-review` |
| Development | `pw-development` |
| Work Items | `pw-work-item` |
| Documentation | `pw-documentation` |
| Static Testing | `pw-testing-static` |
| Spec-driven Testing | `pw-testing-spec` |
| Host API reference (direct lookup; action skills read it section-by-section) | `pw-gitlab-api` / `pw-github-api` / `pw-gitea-api` |

State directory (auto-created, gitignored): `.state-tracking/` — runtime state for `pw-development` and `pw-code-review` skills.
