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
- A review summary has `<!-- claude-review -->` between the marker and the visible line. No other comment has it.
- This applies to every comment on every host, including a comment posted in place of a thread reply or a thread resolution that the host does not offer, and the text of a Gitea review that requests changes.
- The CR description, commit messages and the text of a dismissed approval are not comments and get no role lines.
- The coordinator adds the lines when it posts. Sub-agents return only the text.
