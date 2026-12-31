## Configuration Location

A project keeps its configuration files in one folder, written `<CONFIG_DIR>`. Find it once per run, before reading any of them.

It is in the project root: the folder in which the session was started. Look there, also when you work in a repository or a worktree below or beside it.

Take the first of these that holds a `PROJECT.md`:

1. `.project-workflows/`
2. `.claude/project-config/`

- **Both hold one:** use `.project-workflows/`, and tell the user that `.claude/project-config/PROJECT.md` is not read. Say it once, when you find it: not again in later messages or summaries.
- **Neither holds one:** there is no configuration. Stop here (only `pw-init` goes on): tell the user which folder you looked in, and to start the session in the project root if the project is already configured, otherwise to run `pw-init`. Do not work out the settings from other files, git remotes or running services.

Read every configuration file from that one folder.

`<CONFIG_DIR>` is relative to the project root. A sub-agent never works it out: give it the full path of the folder, as `{config_dir}` in its prompt, or in the dispatch when it has no prompt file. A git worktree may hold no copy of the folder.
