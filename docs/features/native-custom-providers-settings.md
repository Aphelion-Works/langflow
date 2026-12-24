# Native custom providers settings UI

## Summary

**Custom model providers** are configured in Langflow settings at
`/settings/ext/custom-providers` using the same settings shell as MCP and other pages
(`BrainCircuit` icon in the sidebar). The loopback manager web UI (port 8765) is no
longer embedded in an iframe.

## API

Routes live under `/api/v1/extensions/custom-providers` and delegate to the Aphelion
`lfx-custom-providers` `ManagerService`. The UI calls `POST .../save` automatically
after add, edit, or delete so the extension build is applied into the running
Python environment via `sys.executable` without a separate Save control. API errors
surface `ManagerService` `error` strings. Registry wheels are built with
`hatchling` when it is installed, otherwise with a built-in pure-Python wheel
assembler (the server venv does not use `python -m build`).

After a successful save, Langflow calls `load_extension()` on the installed
`lfx-custom-providers` wheel and registers its providers so `GET /api/v1/models` and
`model-provider-policy.registered_providers` include custom providers immediately.
Discovery prefers a wheel under `site-packages` with a generated `extension.json`
over an editable workspace checkout that has no manifest. Resolution also scans
`sys.path` / site-packages and, if needed, the newest built wheel in the manager
outdir. Langflow calls the same registration path at startup and after save.

Each provider selects **OpenAI-compatible** (`/chat/completions`, default) or
**Claude-compatible** (`/messages` with `anthropic-version`). Providers without a
stored protocol remain OpenAI-compatible.

The API base URL is saved on the Custom model providers screen and emitted as
`metadata.base_url` in the built extension. **Settings → Model providers** shows
only the **API key** field for each custom provider (no base URL, no enablement
dropdown). Fixed-URL custom providers can appear configured before a secret is
stored; `api_key_required` stays false so env fallbacks still work. Live discovery uses that saved URL; failures
surface as `discovery_error` on the provider row in the Model providers UI.

The `LlamaCpp` provider icon is registered in `lazyIconImports.ts` for the model
provider picker (llama.cpp extension).

## Extension registration

`langflow_aphelion_extension_bridge.screens` registers the sidebar entry with
`kind: native`. The React route renders `CustomProvidersSettingsPage` when
`screenId` is `custom-providers`.