## Project Workflows Configuration

Config directory: `.claude/project-config/`

### Config Files

- **PROJECT.md** — Central project reference: architecture, repos, tech stacks, source control settings, and worktree conventions. Fill this in first — all other files and skills reference it.
- **STANDARDS.md** — Shared, severity-graded engineering standards (Universal Principles + per-repo) used by `pw-code-review` (as severity floors) and applied by `pw-work-item` and `pw-development`.
- **TEST-MATRIX.md** — Integration test matrix: startup sequence, infrastructure checks, service health checks, and browser tests used by the `pw-testing-static` and `pw-testing-spec` skills.
- **SPEC-MANIFEST.md** — Spec discovery and extraction rules (PRDs, issues, Gherkin `.feature` files), test ID prefixes, and feature priorities used by the `pw-testing-spec` skill.
- **.env.example** — Template for environment variables. Copy to `.env` and fill in values before using operational skills.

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

> **Note:** Fill in `PROJECT.md` first — it is the hub all other files and skills reference.

State directory (auto-created, gitignored): `.state-tracking/` — runtime state for `pw-development` and `pw-code-review` skills.
