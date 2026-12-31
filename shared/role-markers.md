## Role Markers

Every comment that `pw-development` or `pw-code-review` posts on a change request or an issue starts with the role lines of the posting skill, then an empty line, then the comment's text:

```
{hidden marker}
{visible line}

{comment text}
```

| Skill | Hidden marker | Visible line |
|-------|---------------|--------------|
| `pw-development` | `<!-- pw-role: developer -->` | 🛠️ **Developer agent** |
| `pw-code-review` | `<!-- pw-role: reviewer -->` | 🔍 **Reviewer agent** |

- The marker is the very first text of the comment. The visible line has its own line, because Markdown is not rendered on a marker's line.
- A review summary has `<!-- claude-review -->` and its `pw-reviewed` line between the marker and the visible line. No other comment has them.
- This applies to every comment on every host, including a comment posted in place of a thread reply or a thread resolution that the host does not offer, and the text of a Gitea review that requests changes.
- The CR description, commit messages and the text of a dismissed approval are not comments and get no role lines.
- The coordinator adds the lines when it posts. Sub-agents return only the text.

### Which Comments Count

`pw-development` and `pw-code-review` decide by this rule, never by account, which comments they react to: both may use one account, and so may a person. A comment **does not count** when one of these holds:

1. The host wrote it (GitLab `system: true`).
2. It starts with the session's own hidden marker. For `pw-code-review`, `<!-- claude-review -->` at the start is its own marker too (summaries of older versions). Only the start is checked, so a quoted marker has no effect.
3. It has no text: the field is missing, empty or only spaces. Hosts create such entries for an approval or around inline comments. The inline comments themselves count.
4. It belongs to a review that is still a draft (`state: "PENDING"`), inline comments included. Gitea shows a draft to its author. Leave its comments out of what a sub-agent gets, too. Once the review is submitted, they count.

Every other comment counts: the other session's, a person's, another bot's.

**Time of the last check:** the newest `created_at` or `updated_at` (`submitted_at` for a review) among all comments that were read, whoever wrote them. It is the host's time, never the session's clock. Keep its fraction of a second, and compare times as points in time, not as text.
