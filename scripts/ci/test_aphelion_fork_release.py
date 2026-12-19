from __future__ import annotations

from scripts.ci import aphelion_fork_release as release


def _pyproject_with_addons(version: str) -> str:
    return f"""[project]
name = "langflow"
version = "{version}"
dependencies = [
    "langflow-aphelion-extension-bridge==0.1.0",
    # aphelion-extensions:deps-start
    "lfx-llamacpp>=0.1.0,<1.0.0",
    # aphelion-extensions:deps-end
]
"""


def test_first_release_for_upstream_version_always_rev_1():
    decision = release.decide_release(
        upstream_version="1.14.0",
        pyproject_version="1.14.0",
        pyproject_text=_pyproject_with_addons("1.14.0"),
        fork_tags=["1.13.5-rev.9"],
        main_head="abc123",
        latest_tag_name=None,
        latest_tag_sha=None,
    )
    assert decision.action == "create"
    assert decision.tag == "1.14.0-rev.1"


def test_fork_only_commit_bumps_rev_on_same_upstream():
    decision = release.decide_release(
        upstream_version="1.13.5",
        pyproject_version="1.13.5",
        pyproject_text=_pyproject_with_addons("1.13.5"),
        fork_tags=["1.13.5-rev.1"],
        main_head="deadbeef",
        latest_tag_name="1.13.5-rev.1",
        latest_tag_sha="oldsha",
    )
    assert decision.action == "create"
    assert decision.tag == "1.13.5-rev.2"


def test_skips_when_pyproject_behind_upstream():
    decision = release.decide_release(
        upstream_version="1.14.0",
        pyproject_version="1.13.5",
        pyproject_text=_pyproject_with_addons("1.13.5"),
        fork_tags=[],
        main_head="abc",
        latest_tag_name=None,
        latest_tag_sha=None,
    )
    assert decision.action == "skip"
    assert "does not match" in decision.reason
