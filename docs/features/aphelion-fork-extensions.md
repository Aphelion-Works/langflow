# Aphelion fork: extension install and settings screens

## Extension packages in the fork install

Aphelion extension wheels are default dependencies of this fork, pinned by git
revision in the root `pyproject.toml`:

- **`aphelion-extensions:deps-start` … `aphelion-extensions:deps-end`** — version
  ranges on the `langflow` package.
- **`aphelion-extensions:sources-start` … `aphelion-extensions:sources-end`** —
  git `rev` pins for each package under `Aphelion-Works/langflow-extensions`.

**To bump an extension update**, change only the matching `rev` (and range if the
package version changed) inside the `aphelion-extensions:sources` block.

## Client settings screen slot

Extensions may register settings-style screens through the
`langflow.extension_settings_screens` entry-point group. The backend exposes them
at `GET /api/v1/extensions/settings-screens`. The UI adds sidebar links and routes
under `/settings/ext/:screenId`.

Temporary bridge registrations for packages that do not yet ship an entry point
live in `src/aphelion/extension-bridge/`.

## Derivative releases

Tags follow `<upstream-semver>-rev.<n>` (for example `1.13.5-rev.2`). See
`scripts/ci/aphelion_fork_release.py` and `.github/workflows/fork-derivative-release.yml`.