## Tool Mapping

Skills name actions. This file says how your agent tool performs them.

### Rules That Always Apply

**Wait for sub-agent results.** A sub-agent runs in the background and its result arrives in a later turn. Continue with a step that needs the result only after it has arrived. Do not poll for it or run commands to pass the time: when nothing else can be done before it arrives, end your turn. The result can be an error, such as an unavailable model: show the user the error and do not treat the step as done.

**No answer is not an approval.** When no user can answer, a step that needs the user's answer or approval ends the run. A cancelled, failed or unanswered question is not an approval, even if the tool says to continue or to make assumptions. Change nothing more, and end your reply with `Approval missing:` followed by what you need. This rule overrides any loop or exit instruction in a skill.

### Actions

| Action | Claude Code | OpenCode V2 |
|--------|-------------|-------------|
| Dispatch a sub-agent | `Agent` | `subagent`. Set `agent` to `pw-<role>` if that is one of the available sub-agents, otherwise to `general`. `<role>` is the key the dispatch names in `shared/model-tiering.md`; a dispatch with no key uses `general`. If the tool reports an unknown agent, use `general` |
| Choose the sub-agent's model | Per `shared/model-tiering.md` | Do not resolve or pass `model`: the tool forbids it unless the user asks. The agent's OpenCode settings choose it, otherwise the sub-agent runs on the session's model |
| Ask the user | `AskUserQuestion`: at most four questions per call and four options per question; split a longer list across questions | `question` |
| Run one long command | `Bash` in the foreground with `timeout: 600000`. Never `run_in_background`, `Monitor` or `sleep` loops | `shell` with `timeout: 600000`, its 600-second maximum. The default is 120 seconds, and a command that reaches its limit moves to the background. Never set `background` or use `sleep` loops |
| Load another skill | `Skill` | `skill`, by `id` |
| Repeat a skill on a timer | `/loop`, e.g. `/loop 2m /project-workflows:pw-code-review` | `/automation`, e.g. `/automation every 2 minutes, run the pw-code-review skill` |

Checked against Claude Code 2.1.358 and OpenCode 2.7.0.
