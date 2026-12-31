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

## Cloud agent pushes

GitHub often does not enqueue `pull_request` or `push` workflow runs for commits pushed
by automation (Cursor Cloud Agent, `GITHUB_TOKEN`, and similar). The PR head updates,
but Actions stays on the last SHA that was pushed from an interactive session until
someone runs **Actions → Aphelion cursor branch CI → Run workflow** on the PR branch,
or pushes an empty commit locally.