## Environment Setup

Read `config-location.md`, in the same folder as this file, and find `<CONFIG_DIR>`. Then read `<CONFIG_DIR>/PROJECT.md` in full — it contains the project architecture, repository locations, source control settings (host URL, group/org, API base), and credential loading instructions. This is your source of truth. Open the files that it links to only as `config-location.md § Linked files` describes.

> **URL-encode project identifiers** in API calls — e.g., `<GROUP>/my-repo` becomes `<GROUP>%2Fmy-repo` (where applicable for the repository host).

Then read `tool-mapping.md`, in the same folder as this file. It says how to perform the actions the skills name, and holds two rules that always apply: how to wait for sub-agents, and what to do when no user can answer.

### Access Token

A token set in the environment always wins. The credential file `<ENV_FILE_PATH>` is optional and only fills an unset or empty one. Load it with the two lines in the host API's `## Authentication` section, in the same command as each use (API call, push, registry login). Never print it.

In a skill that calls the repository host, run those two lines once before making any change. If no token is found, stop and tell the user which variable to set and which file was checked.

A relative `<ENV_FILE_PATH>` starts at the project root: from another folder, write it as an absolute path. It must contain a `/`, so write a bare file name such as `.env` as `./.env`.
