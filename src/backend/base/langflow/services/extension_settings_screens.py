"""Discover settings-style client screens contributed by installed extensions.

Extensions register screens through the ``langflow.extension_settings_screens``
importlib entry-point group. Each entry point is a zero-argument callable that
returns a list of screen descriptor dicts (or Pydantic models) with:

- ``id`` (str): unique segment for ``/settings/ext/:id``
- ``title`` (str): sidebar label
- ``icon`` (str, optional): Lucide icon name for the sidebar
- ``kind`` (``iframe`` | ``external``, optional): defaults to ``iframe``
- ``iframe_src`` (str, optional): loopback URL embedded when ``kind`` is ``iframe``
- ``external_href`` (str, optional): in-app link target when ``kind`` is ``external``
- ``order`` (int, optional): sort key; lower first
"""

from __future__ import annotations

import importlib.metadata
import re
from functools import cache
from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator

_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_SCREEN_ID_RE = re.compile(r"^[a-z][a-z0-9_-]{0,62}$")


class ExtensionSettingsScreen(BaseModel):
    id: str = Field(description="URL segment under /settings/ext/")
    title: str
    icon: str = "Puzzle"
    kind: Literal["iframe", "external", "native"] = "iframe"
    iframe_src: str | None = None
    external_href: str | None = None
    order: int = 100

    @field_validator("id")
    @classmethod
    def _validate_id(cls, value: str) -> str:
        if not _SCREEN_ID_RE.fullmatch(value):
            msg = "Screen id must be lowercase alphanumeric with hyphens/underscores"
            raise ValueError(msg)
        return value

    @field_validator("iframe_src")
    @classmethod
    def _validate_iframe_src(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"}:
            msg = "iframe_src must use http or https"
            raise ValueError(msg)
        host = (parsed.hostname or "").lower()
        if host not in _LOOPBACK_HOSTS:
            msg = "iframe_src must target loopback (127.0.0.1 or localhost)"
            raise ValueError(msg)
        return value


def _normalize_screen(raw: Any) -> ExtensionSettingsScreen | None:
    if isinstance(raw, ExtensionSettingsScreen):
        return raw
    if isinstance(raw, dict):
        try:
            return ExtensionSettingsScreen.model_validate(raw)
        except (TypeError, ValueError):
            return None
    return None


def _iter_screen_entry_points() -> Iterable[Any]:
    try:
        eps = importlib.metadata.entry_points()
        selected = eps.select(group="langflow.extension_settings_screens")
    except AttributeError:
        all_eps = importlib.metadata.entry_points()
        selected = [ep for ep in all_eps if getattr(ep, "group", None) == "langflow.extension_settings_screens"]
    yield from selected


def _load_screens_from_callable(callable_: Callable[[], Any]) -> list[ExtensionSettingsScreen]:
    try:
        result = callable_()
    except Exception:  # noqa: BLE001 — one bad plugin must not break the list
        return []
    if result is None:
        return []
    if not isinstance(result, list):
        return []
    screens: list[ExtensionSettingsScreen] = []
    for item in result:
        normalized = _normalize_screen(item)
        if normalized is not None:
            screens.append(normalized)
    return screens


@cache
def list_extension_settings_screens() -> tuple[ExtensionSettingsScreen, ...]:
    """Return all extension settings screens from installed entry points."""
    by_id: dict[str, ExtensionSettingsScreen] = {}
    for ep in _iter_screen_entry_points():
        try:
            factory = ep.load()
        except Exception:  # noqa: BLE001, S112 — skip broken entry points
            continue
        if not callable(factory):
            continue
        for screen in _load_screens_from_callable(factory):
            # First registration wins so duplicates do not create route clashes.
            by_id.setdefault(screen.id, screen)
    ordered = sorted(by_id.values(), key=lambda screen: (screen.order, screen.title.lower()))
    return tuple(ordered)


def clear_extension_settings_screens_cache() -> None:
    list_extension_settings_screens.cache_clear()
