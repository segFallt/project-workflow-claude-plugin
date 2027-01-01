## Configuration Location

A project keeps its configuration files in one folder, written `<CONFIG_DIR>`. Find it once per run, before reading any of them.

It is in the project root: the folder in which the session was started. Look there, also when you work in a repository or a worktree below or beside it.

Take the first of these that holds a `PROJECT.md`:

1. `.project-workflows/`
2. `.claude/project-config/`

- **Both hold one:** use `.project-workflows/`, and tell the user that `.claude/project-config/PROJECT.md` is not read. Say it once, when you find it: not again in later messages or summaries.
- **Neither holds one:** there is no configuration. Stop here (only `pw-init` goes on): tell the user which folder you looked in, and to start the session in the project root if the project is already configured, otherwise to run `pw-init`. Do not work out the settings from other files, git remotes or running services.

Read every configuration file from that one folder. Only the files that `PROJECT.md` links to can be elsewhere (see Linked files).

`<CONFIG_DIR>` is relative to the project root. A sub-agent never works it out: give it the full path of the folder, as `{config_dir}` in its prompt, or in the dispatch when it has no prompt file. A git worktree may hold no copy of the folder.

### Linked files

When a section or subsection of `PROJECT.md` holds only a link in place of its text, or a list with one link for each repository, the linked file is its content. Notes below such a link do not change that: they are part of the content too. The link must lead to the document that holds the section's text: a link to anything else, followed by that text, is not one.

- Open a linked file when the current step needs its section, or when the table at the top of `PROJECT.md`, if there is one, says to read it for the task. Otherwise do not. Open the files that a step needs together. For a repository, open only the files of the repositories that the task touches.
- Name each file that you open. Never read the files in `<CONFIG_DIR>` all at once, such as with `*.md`: that opens linked files that no step needs.
- A relative link starts at `<CONFIG_DIR>`. An absolute path is used as it is. The file can be anywhere, also in another repository.
- When you give a sub-agent the text of such a section, give it the content of the linked file and any notes below the link.
- To change such a section, change the linked file and leave the link as it is. Change a note where it is.
- When a file is missing, also one that a sub-agent reports, tell the user which path was tried and go on. If the step would change something on the host based on it, ask first.
