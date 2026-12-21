# Aphelion fork CI triggers

## Branch push CI

Workflow [`.github/workflows/aphelion-cursor-branch-ci.yml`](../../.github/workflows/aphelion-cursor-branch-ci.yml)
runs the reusable [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) on every push to
`cursor/**` branches.

## Why it exists

The main `CI` workflow listens for `pull_request` events (`synchronize`, and so on). Commits
pushed by Cursor Cloud Agent and other automation often update the PR head without enqueueing
new `pull_request` workflow runs. The last runs on
`cursor/aphelion-extension-slot-and-ci-0f9a` stayed on an older SHA until branch `push` CI was
added.

Interactive pushes may still trigger both `pull_request` and `push` CI; concurrency on
`ci.yml` cancels duplicate in-flight runs on the same ref.