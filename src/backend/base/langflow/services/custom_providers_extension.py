"""Load the generated ``lfx-custom-providers`` extension into the model registry."""

from __future__ import annotations

import logging
from importlib import metadata as importlib_metadata
from pathlib import Path  # noqa: TC003

from fastapi import HTTPException, status
from lfx.extension._manifest_pick import resolved_extension_json, select_winning_extension_manifest
from lfx.extension.loader import load_extension
from lfx.extension.loader._plugins import (
    _distribution_manifest_path,
    canonicalize_distribution,
)

logger = logging.getLogger(__name__)

CUSTOM_PROVIDERS_DISTRIBUTION = "lfx-custom-providers"
CUSTOM_PROVIDERS_EXTENSION_ID = "lfx-custom-providers"


def resolve_custom_providers_extension_root() -> Path:
    """Return the package directory that contains a built ``extension.json``."""
    target = canonicalize_distribution(CUSTOM_PROVIDERS_DISTRIBUTION)
    manifests: list[Path] = []
    for dist in importlib_metadata.distributions():
        canonical = dist.metadata.get("Name")
        if not isinstance(canonical, str) or canonicalize_distribution(canonical) != target:
            continue
        manifest_path = _distribution_manifest_path(dist)
        if manifest_path is not None:
            manifests.append(manifest_path)

    winning = select_winning_extension_manifest(manifests)
    extension_json = resolved_extension_json(winning) if winning is not None else None
    if extension_json is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "The lfx-custom-providers wheel is not installed with a generated "
                "extension.json. Save custom providers again after removing any "
                "editable checkout that shadows the wheel."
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


def register_custom_providers_extension() -> list[str]:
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
    if not registered:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Custom providers saved but no model providers were registered from the extension.",
        )
    return registered
