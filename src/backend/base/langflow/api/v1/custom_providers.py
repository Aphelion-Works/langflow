"""HTTP API for the Aphelion custom OpenAI-compatible provider registry."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from langflow.api.utils.core import CurrentActiveUser
from langflow.services.custom_providers_extension import register_custom_providers_extension

router = APIRouter()


class CustomProviderPublic(BaseModel):
    id: str
    canonical_name: str
    display_name: str
    kind: str
    base_url_variable: str
    api_key_variable: str
    base_url: str | None = None
    auth_header_name: str | None = None
    protocol: str = "openai_compatible"
    capabilities: dict[str, bool]


class CustomProviderListResponse(BaseModel):
    providers: list[CustomProviderPublic]
    pending_restart: bool
    current_version: str | None = None
    last_installed_version: str | None = None


class CustomProviderCreateBody(BaseModel):
    display_name: str = Field(min_length=1)
    base_url: str | None = None
    auth_header_name: str | None = None
    protocol: str | None = None


class CustomProviderUpdateBody(BaseModel):
    display_name: str | None = Field(default=None, min_length=1)
    base_url: str | None = None
    auth_header_name: str | None = None
    protocol: str | None = None


def _manager_service():
    try:
        from lfx_custom_providers.manager_service import ManagerService
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="lfx-custom-providers is not installed on this server.",
        ) from exc
    return ManagerService()


def _error_detail(result: dict[str, Any]) -> str:
    for key in ("error", "message", "detail"):
        value = result.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return "Custom provider operation failed."


def _http_error(result: dict[str, Any]) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=_error_detail(result),
    )


def _provider_model(raw: dict[str, Any]) -> CustomProviderPublic:
    payload = dict(raw)
    payload.setdefault("protocol", "openai_compatible")
    return CustomProviderPublic.model_validate(payload)


@router.get("/custom-providers", response_model=CustomProviderListResponse)
async def list_custom_providers(
    current_user: CurrentActiveUser,
) -> CustomProviderListResponse:
    del current_user

    def _run() -> CustomProviderListResponse:
        service = _manager_service()
        listing = service.list_providers(include_endpoints=True)
        if not listing.get("ok"):
            raise _http_error(listing)
        pending = service.pending_restart()
        if not pending.get("ok"):
            raise _http_error(pending)
        return CustomProviderListResponse(
            providers=[_provider_model(item) for item in listing["providers"]],
            pending_restart=bool(pending.get("pending")),
            current_version=pending.get("current_version"),
            last_installed_version=pending.get("last_installed_version"),
        )

    return await asyncio.to_thread(_run)


@router.post(
    "/custom-providers",
    response_model=CustomProviderPublic,
    status_code=status.HTTP_201_CREATED,
)
async def create_custom_provider(
    body: CustomProviderCreateBody,
    current_user: CurrentActiveUser,
) -> CustomProviderPublic:
    del current_user

    def _run() -> CustomProviderPublic:
        service = _manager_service()
        result = service.add_provider(
            body.display_name,
            base_url=body.base_url,
            auth_header_name=body.auth_header_name,
            protocol=body.protocol,
        )
        if not result.get("ok"):
            raise _http_error(result)
        return _provider_model(result["provider"])

    return await asyncio.to_thread(_run)


@router.patch(
    "/custom-providers/{provider_id}",
    response_model=CustomProviderPublic,
)
async def update_custom_provider(
    provider_id: str,
    body: CustomProviderUpdateBody,
    current_user: CurrentActiveUser,
) -> CustomProviderPublic:
    del current_user

    def _run() -> CustomProviderPublic:
        service = _manager_service()
        updates = body.model_dump(exclude_unset=True)
        if "display_name" in updates and updates["display_name"] is not None:
            result = service.rename_provider(provider_id, updates["display_name"])
            if not result.get("ok"):
                raise _http_error(result)
        if "base_url" in updates:
            result = service.update_base_url(provider_id, updates.get("base_url"))
            if not result.get("ok"):
                raise _http_error(result)
        if "auth_header_name" in updates:
            result = service.update_auth_header(provider_id, updates.get("auth_header_name"))
            if not result.get("ok"):
                raise _http_error(result)
        if "protocol" in updates:
            result = service.update_protocol(provider_id, updates.get("protocol"))
            if not result.get("ok"):
                raise _http_error(result)
        listing = service.list_providers(include_endpoints=True)
        if not listing.get("ok"):
            raise _http_error(listing)
        match = next((p for p in listing["providers"] if p["id"] == provider_id), None)
        if match is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Provider not found.")
        return _provider_model(match)

    return await asyncio.to_thread(_run)


@router.delete("/custom-providers/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_custom_provider(
    provider_id: str,
    current_user: CurrentActiveUser,
) -> None:
    del current_user

    def _run() -> None:
        service = _manager_service()
        result = service.remove_provider(provider_id)
        if not result.get("ok"):
            raise _http_error(result)

    await asyncio.to_thread(_run)


class CustomProviderSaveResponse(BaseModel):
    message: str
    wheel: str | None = None
    version: str | None = None
    installed_version: str | None = None
    registered_providers: list[str] = Field(default_factory=list)


@router.post("/custom-providers/save", response_model=CustomProviderSaveResponse)
async def save_custom_providers(
    current_user: CurrentActiveUser,
) -> CustomProviderSaveResponse:
    """Build the registry wheel and install into the running server environment."""
    del current_user

    def _run() -> CustomProviderSaveResponse:
        service = _manager_service()
        registry = service._load_registry()  # noqa: SLF001 — reuse registry path wiring
        if not registry.providers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Add a provider before saving.",
            )
        registry.save()
        built = service.apply_build()
        if not built.get("ok"):
            raise _http_error(built)
        wheel = Path(built["wheel"])
        installed = service.install_wheel(wheel, python=Path(sys.executable))
        if not installed.get("ok"):
            raise _http_error(installed)
        registered = register_custom_providers_extension()
        provider_list = ", ".join(registered)
        return CustomProviderSaveResponse(
            message=installed.get(
                "message",
                f"Providers built, installed, and registered ({provider_list}).",
            ),
            wheel=installed.get("wheel"),
            version=built.get("version"),
            installed_version=installed.get("installed_version"),
            registered_providers=registered,
        )

    return await asyncio.to_thread(_run)
