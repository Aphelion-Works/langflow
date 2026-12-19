from __future__ import annotations

from pathlib import Path

from lfx.extension._manifest_pick import select_winning_extension_manifest


def test_select_winning_prefers_site_packages_extension_json(tmp_path: Path) -> None:
    editable = tmp_path / "workspace" / "src" / "lfx_custom_providers" / "extension.json"
    editable.parent.mkdir(parents=True)
    editable.write_text("{}", encoding="utf-8")

    site = tmp_path / "venv" / "lib" / "python3.12" / "site-packages" / "lfx_custom_providers" / "extension.json"
    site.parent.mkdir(parents=True)
    site.write_text('{"id": "lfx-custom-providers"}', encoding="utf-8")

    winner = select_winning_extension_manifest([editable, site])
    assert winner == site


def test_select_winning_skips_pyproject_without_extension_json(tmp_path: Path) -> None:
    pyproject_only = tmp_path / "checkout" / "pyproject.toml"
    pyproject_only.parent.mkdir(parents=True)
    pyproject_only.write_text("[project]\nname='x'\n", encoding="utf-8")

    built = tmp_path / "site-packages" / "pkg" / "extension.json"
    built.parent.mkdir(parents=True)
    built.write_text("{}", encoding="utf-8")

    winner = select_winning_extension_manifest([pyproject_only, built])
    assert winner == built