# Aphelion fork: extension install and settings screens

## Extension packages in the fork install

Aphelion extension wheels are default dependencies of this fork. Sources are
vendored under `src/aphelion/extensions/` so they resolve against workspace
`lfx` like other bundles.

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

- **Automated:** the Monday 05:00 UTC `sync-upstream-langflow.yml` workflow merges
  upstream `main`, opens a sync PR, then runs `fork-derivative-release.yml` on the
  sync branch only when the merge **bumps the upstream semver** compared to fork
  `main`. Same-version upstream commits do not produce a release.
- **Manual:** `workflow_dispatch` on `fork-derivative-release.yml` (for example
  fork-only `rev` bumps on `main` when upstream version is unchanged).