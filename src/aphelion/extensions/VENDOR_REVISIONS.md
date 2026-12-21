# Vendored Aphelion extension sources

Packages under this directory are copied from
[Aphelion-Works/langflow-extensions](https://github.com/Aphelion-Works/langflow-extensions)
(open PR branches, not necessarily `main`).

| Package | Upstream git `rev` | PR |
| --- | --- | --- |
| `lfx-llamacpp` | `4ee55ede8fb1d2fd25447d52dd2d0d6352ddca88` | #5 |
| `lfx-custom-providers` | `94f9a3d4552e2eb16571d4201435f12f5759fcfc` | #7 |
| `lfx-agent-skills` | `adf015f6de26701bb27e101f14c9d17d874e5aae` | #2 |

**To bump an extension update:** refresh the matching package directory from the
new commit, update this table, then run `uv lock`.

**Initial fork install** (`aphelion-extensions:deps` in `pyproject.toml`) ships
`lfx-llamacpp` and `lfx-custom-providers` only. Vendored sources for parked
extensions (for example `lfx-agent-skills`) stay in-tree for later releases but
are not default dependencies.

`lfx-agent-backups` is CLI-only and is not vendored into the default install
(its PyPI dependency on `langflow-sdk` collides with this monorepo workspace).