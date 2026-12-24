"""Load the generated ``lfx-custom-providers`` extension into the model registry."""

from __future__ import annotations

import contextlib
import logging
import shutil
import site
import sys
import tempfile
import zipfile
from importlib import metadata as importlib_metadata
from pathlib import Path
from typing import TYPE_CHECKING

from fastapi import HTTPException, status
from lfx.extension._manifest_pick import (
    resolved_extension_json,
    select_winning_extension_manifest,
)
from lfx.extension.loader import load_extension
from lfx.extension.loader._plugins import (
    _distribution_canonical_name,
    _distribution_manifest_path,
    canonicalize_distribution,
)

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from lfx_custom_providers.manager_service import ManagerService

CUSTOM_PROVIDERS_DISTRIBUTION = "lfx-custom-providers"
CUSTOM_PROVIDERS_EXTENSION_ID = "lfx-custom-providers"
_PACKAGE_DIR = "lfx_custom_providers"
_WHEEL_EXTRACT_ROOT: Path | None = None
_RUNTIME_SITE_ROOT = Path.home() / ".langflow" / "custom-providers" / "runtime" / "site"

# Vendored extension tree shipped with the Aphelion fork (dev images / monorepo checkouts).
_FORK_VENDORED_CUSTOM_PROVIDERS = (
    Path(__file__).resolve().parents[4] / "aphelion" / "extensions" / "lfx-custom-providers"
)


def resolve_custom_providers_build_source_root() -> Path | None:
    """Return a project tree that contains ``pyproject.toml`` for wheel staging."""
    fork_root = _FORK_VENDORED_CUSTOM_PROVIDERS
    if (fork_root / "pyproject.toml").is_file() and (fork_root / "src" / "lfx_custom_providers").is_dir():
        return fork_root
    try:
        from lfx_custom_providers.packaging import package_root

        root = package_root()
        if (root / "pyproject.toml").is_file() and (root / "src" / "lfx_custom_providers").is_dir():
            return root
    except ImportError:
        return None
    return None


def _invalidate_wheel_extract_cache() -> None:
    global _WHEEL_EXTRACT_ROOT  # noqa: PLW0603 - allow refresh after a new wheel is built
    _WHEEL_EXTRACT_ROOT = None


def _reload_custom_providers_modules() -> None:
    import importlib

    root_name = _PACKAGE_DIR
    for name in list(sys.modules):
        if name == root_name or name.startswith(f"{root_name}."):
            del sys.modules[name]
    with contextlib.suppress(ImportError):
        importlib.import_module(f"{root_name}.generated.hooks")


def _search_roots() -> list[Path]:
    roots: list[Path] = [Path(entry) for entry in sys.path if entry]
    with contextlib.suppress(AttributeError, TypeError):
        roots.extend(Path(path) for path in site.getsitepackages())
    user_site = None
    with contextlib.suppress(AttributeError, TypeError):
        user_site = site.getusersitepackages()
    if user_site:
        roots.append(Path(user_site))
    unique: list[Path] = []
    seen: set[str] = set()
    for root in roots:
        try:
            key = str(root.resolve())
        except OSError:
            key = str(root)
        if key in seen:
            continue
        seen.add(key)
        unique.append(root)
    return unique


def _manifest_paths_on_sys_path() -> list[Path]:
    manifests: list[Path] = []
    for root in _search_roots():
        if not root.is_dir():
            continue
        direct = root / _PACKAGE_DIR / "extension.json"
        if direct.is_file():
            manifests.append(direct)
            continue
        if root.name == "site-packages":
            manifests.extend(path for path in root.glob(f"{_PACKAGE_DIR}/extension.json") if path.is_file())
    return manifests


def _manifest_paths_from_metadata() -> list[Path]:
    target = canonicalize_distribution(CUSTOM_PROVIDERS_DISTRIBUTION)
    manifests: list[Path] = []
    for dist in importlib_metadata.distributions():
        canonical = _distribution_canonical_name(dist)
        if canonical != target:
            continue
        manifest_path = _distribution_manifest_path(dist)
        if manifest_path is None:
            continue
        extension_json = resolved_extension_json(manifest_path)
        if extension_json is not None:
            manifests.append(extension_json)
    return manifests


def _startup_manager_service() -> ManagerService | None:
    try:
        from lfx_custom_providers.manager_service import ManagerService
    except ImportError:
        return None
    return ManagerService(source_root=resolve_custom_providers_build_source_root())


def _newest_built_wheel(service: ManagerService | None = None) -> Path | None:
    manager = service or _startup_manager_service()
    if manager is None:
        return None
    wheels = [path for path in manager.outdir.glob("lfx_custom_providers-*.whl") if path.is_file()]
    if not wheels:
        return None
    return max(wheels, key=lambda path: path.stat().st_mtime)


def _extract_wheel_extension_root(wheel: Path) -> Path | None:
    global _WHEEL_EXTRACT_ROOT  # noqa: PLW0603 - reuse one extraction per process
    if _WHEEL_EXTRACT_ROOT is not None and (_WHEEL_EXTRACT_ROOT / "extension.json").is_file():
        return _WHEEL_EXTRACT_ROOT
    prefix = f"{_PACKAGE_DIR}/"
    try:
        with zipfile.ZipFile(wheel) as archive:
            members = [name for name in archive.namelist() if name.startswith(prefix) and not name.endswith("/")]
            if not any(name.endswith("extension.json") for name in members):
                return None
            destination = Path(tempfile.mkdtemp(prefix="lfx-custom-providers-"))
            for name in members:
                target = destination / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))
            root = destination / _PACKAGE_DIR
            if not (root / "extension.json").is_file():
                return None
            _WHEEL_EXTRACT_ROOT = root
            return root
    except (OSError, zipfile.BadZipFile) as exc:
        logger.warning("Could not read custom providers wheel %s: %s", wheel, exc)
        return None


def _manifest_paths_from_built_wheel() -> list[Path]:
    wheel = _newest_built_wheel()
    if wheel is None:
        return []
    root = _extract_wheel_extension_root(wheel)
    if root is None:
        return []
    return [root / "extension.json"]


def _runtime_package_dir() -> Path:
    return _RUNTIME_SITE_ROOT / _PACKAGE_DIR


def _materialize_custom_providers_runtime(service: ManagerService) -> bool:
    """Sync registry-generated manifests into a runtime package on ``sys.path``."""
    from lfx_custom_providers.manifest import write_generated
    from lfx_custom_providers.packaging import version_for
    from lfx_custom_providers.registry import Registry, RegistryError

    try:
        registry = Registry.load(service.registry_path)
    except (RegistryError, OSError, TypeError, ValueError):
        return False
    if not registry.providers:
        return False

    if not _copy_custom_provider_sources(_runtime_package_dir()):
        return False

    try:
        write_generated(_runtime_package_dir(), registry.providers, version=version_for(registry))
    except RegistryError:
        return False

    site_root = str(_RUNTIME_SITE_ROOT)
    if site_root not in sys.path:
        sys.path.insert(0, site_root)
    _reload_custom_providers_modules()
    return True


def _copy_custom_provider_sources(destination: Path) -> bool:
    source_root = resolve_custom_providers_build_source_root()
    if source_root is not None:
        shutil.copytree(
            source_root / "src" / _PACKAGE_DIR,
            destination,
            dirs_exist_ok=True,
        )
        return True
    try:
        import lfx_custom_providers
    except ImportError:
        return False
    installed = Path(lfx_custom_providers.__file__).resolve().parent
    if not installed.is_dir():
        return False
    shutil.copytree(installed, destination, dirs_exist_ok=True)
    return True


def discover_custom_providers_extension_json_paths() -> list[Path]:
    """Collect every usable ``extension.json`` for the custom-providers package."""
    merged: list[Path] = []
    seen: set[str] = set()
    for manifest in (
        *_manifest_paths_from_metadata(),
        *_manifest_paths_on_sys_path(),
        *_manifest_paths_from_built_wheel(),
    ):
        try:
            key = str(manifest.resolve())
        except OSError:
            key = str(manifest)
        if key in seen:
            continue
        seen.add(key)
        if manifest.is_file():
            merged.append(manifest)
    return merged


def resolve_custom_providers_extension_root() -> Path:
    """Return the package directory that contains a built ``extension.json``."""
    runtime_manifest = _runtime_package_dir() / "extension.json"
    if runtime_manifest.is_file():
        return runtime_manifest.parent

    manifests = discover_custom_providers_extension_json_paths()
    winning = select_winning_extension_manifest(manifests)
    extension_json = resolved_extension_json(winning) if winning is not None else None
    if extension_json is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "The lfx-custom-providers wheel is not installed with a generated "
                "extension.json. Save custom providers again to build and install the wheel."
            ),
        )
    return extension_json.parent


def _unregister_custom_providers_extension() -> None:
    from lfx.base.models import provider_registry

    for name in list(provider_registry.registered_provider_names()):
        descriptor = provider_registry.get_provider_descriptor(name)
        if descriptor is None or descriptor.origin is None:
            continue
        if descriptor.origin.extension_id == CUSTOM_PROVIDERS_EXTENSION_ID:
            provider_registry.unregister_provider(name)


def register_custom_providers_extension(*, require_providers: bool = True) -> list[str]:
    """Reload model providers from the installed custom-providers wheel."""
    root = resolve_custom_providers_extension_root()
    _unregister_custom_providers_extension()

    result = load_extension(
        root,
        distribution=canonicalize_distribution(CUSTOM_PROVIDERS_DISTRIBUTION),
    )
    if not result.ok:
        detail = "; ".join(error.message for error in result.errors) or "Custom provider extension failed to load."
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

    for warning in result.warnings:
        logger.warning("Custom providers extension load warning: %s", warning.message)

    from lfx.base.models import provider_registry

    registered = [
        name
        for name in provider_registry.registered_provider_names()
        if (descriptor := provider_registry.get_provider_descriptor(name))
        and descriptor.origin
        and descriptor.origin.extension_id == CUSTOM_PROVIDERS_EXTENSION_ID
    ]
    if require_providers and not registered:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Custom providers saved but no model providers were registered from the extension.",
        )
    return registered


def _ensure_custom_providers_wheel_installed_at_startup() -> None:
    """Build and install the registry wheel so generated validator hooks exist."""
    service = _startup_manager_service()
    if service is None:
        return

    try:
        preview = service.build_preview()
        if not preview.get("ok"):
            logger.debug(
                "Custom providers registry unavailable at startup: %s",
                preview.get("message", preview),
            )
            return
        if preview.get("provider_count", 0) == 0:
            return

        if not _materialize_custom_providers_runtime(service):
            logger.warning("Could not materialize custom providers runtime package from the saved registry.")

        source_root = resolve_custom_providers_build_source_root()
        if source_root is None:
            logger.debug(
                "Custom providers wheel source tree is unavailable; will reuse an existing wheel in %s if present.",
                service.outdir,
            )

        built = service.apply_build()
        wheel: Path | None
        if built.get("ok"):
            wheel = Path(built["wheel"])
            _invalidate_wheel_extract_cache()
        else:
            logger.warning(
                "Custom providers startup wheel build failed: %s",
                built.get("error") or built.get("message") or built,
            )
            wheel = _newest_built_wheel(service)
            if wheel is None:
                logger.warning("No custom providers wheel is available to install after build failure.")
                return

        installed = service.install_wheel(wheel, python=Path(sys.executable))
        if not installed.get("ok"):
            logger.warning(
                "Custom providers startup wheel install failed: %s",
                installed.get("message", installed),
            )
            return
        _invalidate_wheel_extract_cache()
        _reload_custom_providers_modules()
    except Exception:
        logger.exception("Custom providers startup wheel build or install failed; Langflow will continue.")


def register_custom_providers_at_startup() -> list[str]:
    """Build/install the registry wheel when needed, then register providers."""
    with contextlib.suppress(Exception):
        _ensure_custom_providers_wheel_installed_at_startup()
    try:
        names = register_custom_providers_extension(require_providers=False)
    except HTTPException as exc:
        if exc.status_code in {status.HTTP_503_SERVICE_UNAVAILABLE, status.HTTP_400_BAD_REQUEST}:
            logger.debug("Custom providers extension not loaded at startup: %s", exc.detail)
            return []
        raise

    from lfx.base.models import provider_registry

    for name in names:
        if provider_registry.validator_for(name) is None:
            logger.warning(
                "Custom provider %r registered at startup without a validator callable",
                name,
            )
    return names
