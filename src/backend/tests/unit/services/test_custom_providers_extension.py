from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from langflow.services.custom_providers_extension import (
    CUSTOM_PROVIDERS_EXTENSION_ID,
    discover_custom_providers_extension_json_paths,
    register_custom_providers_at_startup,
    register_custom_providers_extension,
    resolve_custom_providers_extension_root,
)
from lfx.base.models import provider_registry
from lfx.extension.loader._types import LoadResult


def _minimal_custom_providers_manifest() -> dict:
    return {
        "id": CUSTOM_PROVIDERS_EXTENSION_ID,
        "version": "0.1.0+r.abc",
        "name": "Custom providers",
        "lfx": {"compat": ["1"]},
        "providers": [
            {
                "name": "Acme LLM",
                "provider_id": "custom.acme",
                "display_name": "Acme LLM",
                "metadata": {
                    "icon": "Bot",
                    "max_tokens_field_name": "max_tokens",
                    "variables": [
                        {
                            "variable_name": "API Key",
                            "variable_key": "ACME_API_KEY",
                            "required": True,
                            "is_secret": True,
                            "is_list": False,
                            "options": [],
                            "langchain_param": "api_key",
                        }
                    ],
                    "mapping": {"model_class": "ChatOpenAI", "model_param": "model"},
                },
                "model_class": {"module": "langchain_openai", "attr": "ChatOpenAI"},
                "api_key_required": True,
                "live": False,
            }
        ],
    }


@pytest.fixture(autouse=True)
def _clear_provider_registry():
    provider_registry.clear()
    yield
    provider_registry.clear()


def test_discover_finds_extension_json_on_sys_path_when_metadata_empty(
    tmp_path, monkeypatch
):
    site_pkg = tmp_path / "site-packages" / "lfx_custom_providers" / "extension.json"
    site_pkg.parent.mkdir(parents=True)
    site_pkg.write_text("{}", encoding="utf-8")

    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._manifest_paths_from_metadata",
        list,
    )
    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._search_roots",
        lambda: [tmp_path / "site-packages"],
    )

    paths = discover_custom_providers_extension_json_paths()
    assert paths == [site_pkg]


def test_resolve_prefers_site_packages_manifest(tmp_path, monkeypatch):
    site_pkg = tmp_path / "site-packages" / "lfx_custom_providers" / "extension.json"
    site_pkg.parent.mkdir(parents=True)
    site_pkg.write_text(json.dumps(_minimal_custom_providers_manifest()), encoding="utf-8")

    workspace_pkg = tmp_path / "workspace" / "src" / "lfx_custom_providers"
    workspace_pkg.mkdir(parents=True)

    monkeypatch.setattr(
        "langflow.services.custom_providers_extension.discover_custom_providers_extension_json_paths",
        lambda: [site_pkg],
    )

    assert resolve_custom_providers_extension_root() == site_pkg.parent


def test_register_custom_providers_extension_loads_providers(tmp_path, monkeypatch):
    root = tmp_path / "lfx_custom_providers"
    root.mkdir()
    (root / "extension.json").write_text(json.dumps(_minimal_custom_providers_manifest()), encoding="utf-8")

    monkeypatch.setattr(
        "langflow.services.custom_providers_extension.resolve_custom_providers_extension_root",
        lambda: root,
    )

    names = register_custom_providers_extension()
    assert names == ["Acme LLM"]
    assert provider_registry.is_registered("Acme LLM")


def test_startup_registration_swallows_missing_manifest(monkeypatch):
    def _missing():
        raise HTTPException(status_code=503, detail="no manifest")

    monkeypatch.setattr(
        "langflow.services.custom_providers_extension.resolve_custom_providers_extension_root",
        _missing,
    )
    assert register_custom_providers_at_startup() == []


def test_register_raises_when_load_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "langflow.services.custom_providers_extension.resolve_custom_providers_extension_root",
        lambda: tmp_path,
    )
    failed = LoadResult(slot="official", source_path=tmp_path)
    failed.errors.append(MagicMock(message="manifest-not-found"))

    with (
        patch("langflow.services.custom_providers_extension.load_extension", return_value=failed),
        pytest.raises(HTTPException) as exc,
    ):
        register_custom_providers_extension()
    assert exc.value.status_code == 400
