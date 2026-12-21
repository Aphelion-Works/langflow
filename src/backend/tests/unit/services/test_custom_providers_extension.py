from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from langflow.services.custom_providers_extension import (
    CUSTOM_PROVIDERS_EXTENSION_ID,
    _ensure_custom_providers_wheel_installed_at_startup,
    discover_custom_providers_extension_json_paths,
    register_custom_providers_at_startup,
    register_custom_providers_extension,
    resolve_custom_providers_build_source_root,
    resolve_custom_providers_extension_root,
)
from lfx.base.models import provider_registry
from lfx.extension.loader._types import LoadResult
from lfx_custom_providers.manager_service import ManagerService
from lfx_custom_providers.registry import Registry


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


@pytest.fixture(autouse=True)
def _isolate_runtime_custom_providers(monkeypatch, tmp_path):
    from langflow.services import custom_providers_extension as cpe

    monkeypatch.setattr(cpe, "_RUNTIME_SITE_ROOT", tmp_path / "runtime" / "site")


def test_discover_finds_extension_json_on_sys_path_when_metadata_empty(tmp_path, monkeypatch):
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


def test_startup_ensure_builds_wheel_when_registry_has_providers(monkeypatch, tmp_path):
    mock_service = MagicMock()
    mock_service.build_preview.return_value = {"ok": True, "provider_count": 1}
    wheel_path = tmp_path / "custom.whl"
    wheel_path.write_text("", encoding="utf-8")
    mock_service.apply_build.return_value = {"ok": True, "wheel": str(wheel_path)}
    mock_service.install_wheel.return_value = {"ok": True}

    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._startup_manager_service",
        lambda: mock_service,
    )
    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._materialize_custom_providers_runtime",
        lambda _service: True,
    )

    _ensure_custom_providers_wheel_installed_at_startup()

    mock_service.apply_build.assert_called_once()
    mock_service.install_wheel.assert_called_once()


def test_startup_registration_swallows_missing_manifest(monkeypatch):
    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._ensure_custom_providers_wheel_installed_at_startup",
        lambda: None,
    )

    def _missing():
        raise HTTPException(status_code=503, detail="no manifest")

    monkeypatch.setattr(
        "langflow.services.custom_providers_extension.resolve_custom_providers_extension_root",
        _missing,
    )
    assert register_custom_providers_at_startup() == []


def test_startup_survives_missing_stage_pyproject(monkeypatch, tmp_path):
    mock_service = MagicMock()
    mock_service.build_preview.return_value = {"ok": True, "provider_count": 1}
    missing_pyproject = tmp_path / "dist" / ".stage" / "pyproject.toml"
    mock_service.apply_build.side_effect = FileNotFoundError(missing_pyproject)
    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._startup_manager_service",
        lambda: mock_service,
    )

    _ensure_custom_providers_wheel_installed_at_startup()


def test_startup_survives_apply_build_failure_message(monkeypatch, tmp_path):
    mock_service = MagicMock()
    mock_service.build_preview.return_value = {"ok": True, "provider_count": 1}
    mock_service.apply_build.return_value = {
        "ok": False,
        "message": "No such file or directory: '.stage/pyproject.toml'",
    }
    mock_service.outdir = tmp_path / "dist"
    mock_service.outdir.mkdir(parents=True)
    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._startup_manager_service",
        lambda: mock_service,
    )
    monkeypatch.setattr(
        "langflow.services.custom_providers_extension._ensure_custom_providers_wheel_installed_at_startup",
        lambda: None,
    )

    assert register_custom_providers_at_startup() == []


def test_startup_registers_validator_for_registry_providers(monkeypatch, tmp_path):
    from langflow.services import custom_providers_extension as cpe

    source_root = resolve_custom_providers_build_source_root()
    if source_root is None:
        pytest.skip("vendored lfx-custom-providers project tree is not available")

    registry_path = tmp_path / "registry.json"
    outdir = tmp_path / "dist"

    registry = Registry.load(registry_path)
    registry.add("Startup Test Co", base_url="http://127.0.0.1:9/v1")
    registry.save()

    service = ManagerService(
        registry_path=registry_path,
        state_path=tmp_path / "manager-state.json",
        outdir=outdir,
        source_root=source_root,
    )

    monkeypatch.setattr(cpe, "_startup_manager_service", lambda: service)
    monkeypatch.setattr(
        service,
        "install_wheel",
        lambda *_args, **_kwargs: {"ok": True, "wheel": "unused"},
    )
    monkeypatch.setattr(
        "lfx_custom_providers.packaging._build_staged_wheel_hatchling",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(OSError("hatchling missing")),
    )

    names = register_custom_providers_at_startup()
    assert len(names) == 1
    validator = provider_registry.validator_for(names[0])
    assert validator is not None
    assert callable(validator)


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
