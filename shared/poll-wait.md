## Poll Wait

Wait for a change request's CI or review activity without spending model turns. The bundled script polls the host (GET only) and returns only when the watched state changes or a chunk ends.

### Wait in the current turn

The wait is part of the work, and blocking on it is intended. Start it, and re-invoke it, in the same turn until the caller's exit condition is met. Without a wait budget there is no limit: hundreds of chunks with no change are normal, and stopping early is the user's decision, so never set a limit of your own, in calls or time, however impractical the wait seems. A report you write between calls is a progress note: make the next call in the same turn. Never end your turn to wait later or to ask whether to wait: once your turn ends, nothing wakes you. This does not apply when a step needs the user's answer or a sub-agent's result, or when a result below says to stop.

### Command

Run it as `tool-mapping.md` gives for **Run one long command**, on one line and as the whole command (no `source`, `cd` or `&&` around it, so the pre-approved permission rule matches).

```bash
python3 <PLUGIN_ROOT>/scripts/poll-until-change.py --host <host> --watch <pipeline|cr-activity> --api-base <API_BASE_URL> --cr <project>:<iid> [--cr ...] --token-env <TOKEN_ENV_VAR> --env-file <ENV_FILE_PATH> [--ignore-role developer|reviewer] [--fingerprint '<last fingerprint>'] --max-wait <MAX_WAIT>
```

- `<PLUGIN_ROOT>`: the `Plugin root:` line of the invoking skill.
- `<host>`: `gitlab`, `github` or `gitea`, per the `PROJECT.md § Source Control` platform. `<API_BASE_URL>`: that section's API base.
- `<project>`: the unencoded project path (`<GROUP>/<repo>` or `<OWNER>/<repo>`). `<iid>`: the CR number.
- `--token-env` takes the variable **name**; the script reads the value from the environment, or from `--env-file` when unset. Never pass a token.
- `--ignore-role` (`cr-activity` only): the calling skill's role, whose own comments are not a change. Which comments count is in `role-markers.md § Which Comments Count`. On GitLab and Gitea, resolving a thread that holds such a comment is a change too.
- `<MAX_WAIT>`: `540`, or the seconds left in the caller's wait budget if fewer. The chunk, start-up included, ends within it.
- Without `--fingerprint`, or for a `--cr` missing from it, the current state is returned at once. A fingerprint from the other `--watch` kind never matches, so keep one per kind.

### Result

stdout is one JSON object: `fingerprint`, `changed[]`, `elapsed_s`, and `targets` keyed `<project>:<iid>`, each with its own `fingerprint` entry and a `summary`:
- `pipeline`: `status` (`none`, `running`, `success`, `failed`, `canceled`, `skipped` = CI did not run), `terminal`, `sha`
- `cr-activity`: `state` (`open`, `merged`, `closed`), `head_sha`, `latest_activity`

| Exit | Meaning | Action |
|------|---------|--------|
| `0` | Changed (or first read) | Persist the fingerprint; act on the `changed` targets |
| `5` | Chunk ended with no change | Re-invoke with the same `--fingerprint` and `--max-wait` = min(540, budget left) until the caller's wait budget (sum of `elapsed_s`) is spent |
| `3` | Token rejected repeatedly | Stop waiting; tell the user the token was rejected and wait for guidance |
| `4` | Bad arguments or unknown CR | Fix the arguments; never re-run unchanged. If you cannot fix them, stop waiting, show the user the error and wait for guidance |
| Any other code | The script did not run | Stop waiting, show the user the error output, and wait for guidance. Never re-run unchanged |

Transient errors (401/5xx/network) are retried and logged to stderr; report them only with exit `3` or `4`.
