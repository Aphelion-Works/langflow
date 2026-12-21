# Aphelion fork: extension install and settings screens

## Extension packages in the fork install

Default fork install dependencies (between `aphelion-extensions:deps-start` and
`aphelion-extensions:deps-end` in `pyproject.toml`) ship **llama.cpp** and
**custom providers** for the initial release. Other extension sources may be
vendored under `src/aphelion/extensions/` without being installed by default
(for example **GitHub Agent Skills** and **agent backups**, parked until a later
release).

- **`aphelion-extensions:deps-start` … `aphelion-extensions:deps-end`** — version
  ranges on the `langflow` package.
- **`src/aphelion/extensions/VENDOR_REVISIONS.md`** — upstream git `rev` per package.

**To bump an extension update**, refresh the package directory from
`Aphelion-Works/langflow-extensions`, update `VENDOR_REVISIONS.md`, and run
`uv lock`.

## Client settings screen slot

Extensions may register settings-style screens through the
`langflow.extension_settings_screens` entry-point group. The backend exposes them
at `GET /api/v1/extensions/settings-screens`. The UI adds sidebar links and routes
under `/settings/ext/:screenId`.

Temporary bridge registrations for packages that do not yet ship an entry point
live in `src/aphelion/extension-bridge/`.

## Derivative releases

Tags follow `<upstream-semver>-rev.<n>` (for example `1.13.5-rev.2`). See
`scripts/ci/aphelion_fork_release.py`.

- **Automated:** `sync-upstream-langflow.yml` (every 6 hours) merges upstream
  `main` and opens a sync PR. The chained release step runs only when
  `langflow-ai/langflow` has a **GitHub release** with **no** matching
  `<version>-rev.*` fork tag yet, then may cut `<version>-rev.1` (not for
  ordinary new upstream commits alone).
- **Manual:** `workflow_dispatch` on `fork-derivative-release.yml` for fork-only
  `<version>-rev.(n+1)` bumps (`scripts/ci/aphelion_fork_release.py` rules).