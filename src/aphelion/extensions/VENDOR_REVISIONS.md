# Vendored Aphelion extension sources

Packages under this directory are copied from
[Aphelion-Works/langflow-extensions](https://github.com/Aphelion-Works/langflow-extensions)
(open PR branches, not necessarily `main`).

| Package | Upstream git `rev` | PR |
| --- | --- | --- |
| `lfx-llamacpp` | `4ee55ede8fb1d2fd25447d52dd2d0d6352ddca88` | #5 |
| `lfx-custom-providers` | `94f9a3d4552e2eb16571d4201435f12f5759fcfc` | #7 |
| `lfx-agent-backups` | `a9e898de163ccafcac3ee886ec71117d0ebfeb3c` | #10 |
| `lfx-agent-skills` | `adf015f6de26701bb27e101f14c9d17d874e5aae` | #2 |

**To bump an extension update:** refresh the matching package directory from the
new commit, update this table, then run `uv lock`.

**Initial fork install** (`aphelion-extensions:deps` in `pyproject.toml`) ships
`lfx-llamacpp`, `lfx-custom-providers`, and `lfx-agent-backups`. Vendored
sources for parked extensions (for example `lfx-agent-skills`) stay in-tree for
later releases but are not default dependencies.