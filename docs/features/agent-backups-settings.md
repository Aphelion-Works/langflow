# Agent backups settings (extension UI)

`lfx-agent-backups` (langflow-extensions PR #10) registers a native settings
screen at `/settings/ext/agent-backups`. The fork vendors the Python package under
`src/aphelion/extensions/lfx-agent-backups/` and wires:

- `langflow.extension_settings_screens` entry point (`screens.collect_screens`)
- `lfx_agent_backups.api` router mounted on `langflow.api.v1.extensions`
- React page and `use-agent-backups` query hooks (from the extension contrib UI)

Sync and restore call the same export path as the CLI; the Langflow server process
needs `LANGFLOW_API_KEY` for HTTP export.