# Vendored Aphelion extension sources

Packages under this directory are copied from
[Aphelion-Works/langflow-extensions](https://github.com/Aphelion-Works/langflow-extensions)
(open PR branches, not necessarily `main`).

| Package | Upstream git `rev` | PR |
| --- | --- | --- |
| `lfx-llamacpp` | `2fda1881e3b0e2e6db93e93b61f97cbf4363ea67` | #5 |
| `lfx-custom-providers` | `cd6850492f8f20356cd3797188e887e538805247` | #7 |
| `lfx-agent-skills` | `adf015f6de26701bb27e101f14c9d17d874e5aae` | #2 |

**To bump an extension update:** refresh the matching package directory from the
new commit, update this table, then run `uv lock`.

`lfx-agent-backups` is CLI-only and is not vendored into the default install
(its PyPI dependency on `langflow-sdk` collides with this monorepo workspace).