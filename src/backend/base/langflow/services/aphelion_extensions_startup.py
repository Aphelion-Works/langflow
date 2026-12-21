"""Register vendored Aphelion extension wheels that are default dependencies."""

from __future__ import annotations

import logging
from importlib import metadata as importlib_metadata
from pathlib import Path

from lfx.extension.loader import load_extension
from lfx.extension.loader._plugins import canonicalize_distribution

logger = logging.getLogger(__name__)

LLAMACPP_DISTRIBUTION = "lfx-llamacpp"
LLAMACPP_EXTENSION_ID = "lfx-llamacpp"


def _package_root(distribution: str, import_name: str) -> Path | None:
    try:
        module = __import__(import_name)
    except ImportError:
        return None
    module_file = getattr(module, "__file__", None)
    if not module_file:
        return None
    root = Path(module_file).resolve().parent
    if (root / "extension.json").is_file():
        return root
    try:
        files = importlib_metadata.files(distribution)
    except importlib_metadata.PackageNotFoundError:
        return None
    if files is None:
        return None
    for entry in files:
        path = Path(str(entry))
        if path.match(f"{import_name}/extension.json"):
            return path.parent
    return None


def register_llamacpp_extension_at_startup() -> list[str]:
    """Load ``lfx-llamacpp`` so model metadata and validators are available."""
    root = _package_root(LLAMACPP_DISTRIBUTION, "lfx_llamacpp")
    if root is None or not (root / "extension.json").is_file():
        logger.debug("%s is not installed with extension.json", LLAMACPP_DISTRIBUTION)
        return []

    result = load_extension(
        root,
        distribution=canonicalize_distribution(LLAMACPP_DISTRIBUTION),
    )
    if not result.ok:
        detail = "; ".join(error.message for error in result.errors) or "llama.cpp extension failed to load."
        logger.warning("Could not load %s at startup: %s", LLAMACPP_DISTRIBUTION, detail)
        return []

    from lfx.base.models import provider_registry

    return [
        name
        for name in provider_registry.registered_provider_names()
        if (descriptor := provider_registry.get_provider_descriptor(name))
        and descriptor.origin
        and descriptor.origin.extension_id == LLAMACPP_EXTENSION_ID
    ]


def register_aphelion_default_extensions_at_startup() -> list[str]:
    """Best-effort registration for Aphelion extensions shipped in the fork install."""
    registered: list[str] = []
    registered.extend(register_llamacpp_extension_at_startup())
    return registered
