# Agent backups (per-project UI)

`lfx-agent-backups` (langflow-extensions PR #10) exposes a project-scoped FastAPI
router only — no `langflow.extension_settings_screens` entry point.

The fork mounts `lfx_agent_backups.api` on `langflow.api.v1.extensions` and shows
`ProjectAgentBackupPanel` on the project flows home (`/folder/{folderId}`), directly
under the flows header and beside the same export context as the project ZIP download.

API base: `/api/v1/extensions/projects/{project_id}/agent-backups`.

Sync and restore export flows in that project only. The Langflow server needs
`LANGFLOW_API_KEY` for HTTP export.