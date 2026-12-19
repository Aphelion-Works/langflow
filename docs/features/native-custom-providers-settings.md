# Native custom providers settings UI

## Summary

Custom providers are configured in Langflow settings at `/settings/ext/custom-providers`
using the same settings shell as MCP and other pages. The loopback manager web UI
(port 8765) is no longer embedded in an iframe.

## API

Routes live under `/api/v1/extensions/custom-providers` and delegate to the Aphelion
`lfx-custom-providers` `ManagerService`. Save applies the extension build into the
running Python environment via `sys.executable`.

## Extension registration

`langflow_aphelion_extension_bridge.screens` registers the sidebar entry with
`kind: native`. The React route renders `CustomProvidersSettingsPage` when
`screenId` is `custom-providers`.