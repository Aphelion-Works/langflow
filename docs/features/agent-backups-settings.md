# Agent backups (parked)

`lfx-agent-backups` ([langflow-extensions PR #10](https://github.com/Aphelion-Works/langflow-extensions/pull/10))
is **vendored** under `src/aphelion/extensions/lfx-agent-backups/` but **not** part
of the initial fork install and **not** wired into the running fork UI or API.

**Default install** ships only `lfx-llamacpp` and `lfx-custom-providers` (see
`docs/features/aphelion-fork-extensions.md`).

To enable later:

1. Add `lfx-agent-backups` back to `aphelion-extensions:deps` and `[tool.uv.sources]` in `pyproject.toml`, then `uv lock`.
2. Mount `lfx_agent_backups.api` on `langflow.api.v1.extensions` (see the package contrib README).
3. Copy UI from `contrib/langflow-desktop-agent-backups-ui/` into `src/frontend/` and add a project **Backup** tab (or follow the contrib integration guide).

Per-project API (when enabled): `/api/v1/extensions/projects/{project_id}/agent-backups`.