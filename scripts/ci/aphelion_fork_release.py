#!/usr/bin/env python3
"""Compute the next Aphelion fork derivative release tag.

Tag pattern: ``<upstream-semver>-rev.<n>`` (example: ``1.13.5-rev.2``).

Rules (encoded for the fork release workflow):

1. **New upstream version** — when upstream ships ``V``, the fork's first
   release for that version is always ``V-rev.1``. The revision counter does
   **not** carry forward from a previous upstream version (``1.13.5-rev.9``
   does not influence ``1.14.0-rev.1``).
2. **Fork-only changes** — commits on ``main`` after ``V-rev.n`` that are not
   covered by an upstream release bump ``n`` to ``V-rev.(n+1)`` for the **same**
   upstream version ``V``.
3. **Derivative only** — never invent a tag whose upstream semver was not
   published by ``langflow-ai/langflow``. The active upstream version is the
   latest upstream GitHub release; the fork ``pyproject.toml`` version must match
   it before a ``V-rev.*`` tag is emitted.
4. **Fork addons** — a release is allowed only when fork extension packaging
   markers are present (Aphelion extension bridge + git-pinned extension deps).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

_FORK_TAG_RE = re.compile(
    r"^(?:v)?(?P<version>\d+\.\d+\.\d+)-rev\.(?P<rev>\d+)$",
)
_APHELION_DEPS_START = "# aphelion-extensions:deps-start"
_APHELION_DEPS_END = "# aphelion-extensions:deps-end"
_BRIDGE_PACKAGE = "langflow-aphelion-extension-bridge"


@dataclass(frozen=True)
class ForkTag:
    version: str
    rev: int
    raw: str


def parse_fork_tag(tag: str) -> ForkTag | None:
    match = _FORK_TAG_RE.match(tag.strip())
    if not match:
        return None
    return ForkTag(version=match.group("version"), rev=int(match.group("rev")), raw=tag)


def max_rev_for_version(tags: list[str], upstream_version: str) -> int:
    revs = []
    for tag in tags:
        parsed = parse_fork_tag(tag)
        if parsed and parsed.version == upstream_version:
            revs.append(parsed.rev)
    return max(revs) if revs else 0


def fork_addons_present(pyproject_text: str) -> bool:
    if _APHELION_DEPS_START not in pyproject_text or _APHELION_DEPS_END not in pyproject_text:
        return False
    block_start = pyproject_text.index(_APHELION_DEPS_START)
    block_end = pyproject_text.index(_APHELION_DEPS_END)
    block = pyproject_text[block_start:block_end]
    return _BRIDGE_PACKAGE in block


def parse_pyproject_version(pyproject_text: str) -> str | None:
    for line in pyproject_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("version = "):
            value = stripped.split("=", 1)[1].strip().strip('"').strip("'")
            return value
    return None


@dataclass(frozen=True)
class ReleaseDecision:
    action: str
    tag: str | None = None
    reason: str = ""

    def to_json(self) -> dict:
        return {"action": self.action, "tag": self.tag, "reason": self.reason}


def decide_release(
    *,
    upstream_version: str,
    pyproject_version: str,
    pyproject_text: str,
    fork_tags: list[str],
    main_head: str,
    latest_tag_name: str | None,
    latest_tag_sha: str | None,
) -> ReleaseDecision:
    """Return whether to create a new ``<version>-rev.n`` tag on ``main_head``."""
    if not fork_addons_present(pyproject_text):
        return ReleaseDecision(
            action="skip",
            reason="Fork extension packaging block or bridge package is missing from pyproject.toml",
        )

    if pyproject_version != upstream_version:
        return ReleaseDecision(
            action="skip",
            reason=(
                f"Fork pyproject version {pyproject_version} does not match latest "
                f"upstream release {upstream_version}; merge upstream before releasing"
            ),
        )

    max_rev = max_rev_for_version(fork_tags, upstream_version)
    if max_rev == 0:
        return ReleaseDecision(
            action="create",
            tag=f"{upstream_version}-rev.1",
            reason=(
                f"First derivative release for upstream {upstream_version}; "
                "revision resets to 1 (does not inherit from prior upstream versions)"
            ),
        )

    latest_for_version = f"{upstream_version}-rev.{max_rev}"

    if latest_tag_sha == main_head:
        return ReleaseDecision(
            action="skip",
            reason=f"main already tagged as {latest_for_version}",
        )

    # Fork-only commits since the last rev — bump x for the same upstream version.
    next_rev = max_rev + 1
    return ReleaseDecision(
        action="create",
        tag=f"{upstream_version}-rev.{next_rev}",
        reason=(
            f"Fork-only commits on main after {latest_for_version}; "
            f"bump revision to {next_rev} for upstream {upstream_version}"
        ),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Aphelion fork derivative release tag helper")
    parser.add_argument("--upstream-version", required=True)
    parser.add_argument("--pyproject", type=Path, default=Path("pyproject.toml"))
    parser.add_argument("--fork-tags-json", type=Path, help="JSON array of tag names")
    parser.add_argument("--main-head", required=True)
    parser.add_argument("--latest-tag-name", default="")
    parser.add_argument("--latest-tag-sha", default="")
    parser.add_argument("--output", type=Path, help="Write JSON decision to this file")
    args = parser.parse_args(argv)

    pyproject_text = args.pyproject.read_text(encoding="utf-8")
    pyproject_version = parse_pyproject_version(pyproject_text)
    if not pyproject_version:
        print("Could not parse version from pyproject.toml", file=sys.stderr)
        return 1

    if args.fork_tags_json:
        fork_tags = json.loads(args.fork_tags_json.read_text(encoding="utf-8"))
    else:
        fork_tags = []

    latest_name = args.latest_tag_name or None
    latest_sha = args.latest_tag_sha or None

    decision = decide_release(
        upstream_version=args.upstream_version,
        pyproject_version=pyproject_version,
        pyproject_text=pyproject_text,
        fork_tags=fork_tags,
        main_head=args.main_head,
        latest_tag_name=latest_name,
        latest_tag_sha=latest_sha,
    )

    payload = decision.to_json()
    if args.output:
        args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())