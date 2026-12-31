"""Choose the best extension manifest when several installs share a distribution name."""

from __future__ import annotations

from pathlib import Path  # noqa: TC003


def resolved_extension_json(manifest_path: Path) -> Path | None:
    """Return the ``extension.json`` path for a manifest location, if it exists."""
    if manifest_path.name == "extension.json":
        return manifest_path if manifest_path.is_file() else None
    if manifest_path.name == "pyproject.toml":
        candidate = manifest_path.parent / "extension.json"
        return candidate if candidate.is_file() else None
    return None


def extension_manifest_sort_key(manifest_path: Path) -> tuple[int, int, str]:
    """Rank manifest paths: complete ``extension.json`` in site-packages wins."""
    extension_json = resolved_extension_json(manifest_path)
    if extension_json is not None:
        kind = 0
        resolved = extension_json
    elif manifest_path.name == "pyproject.toml":
        kind = 2
        resolved = manifest_path
    else:
        kind = 1
        resolved = manifest_path
    in_site_packages = 0 if "site-packages" in resolved.as_posix() else 1
    return (kind, in_site_packages, str(resolved))


def select_winning_extension_manifest(manifest_paths: list[Path]) -> Path | None:
    """Pick the manifest path to use when multiple installs share a canonical name."""
    if not manifest_paths:
        return None
    complete = [path for path in manifest_paths if resolved_extension_json(path) is not None]
    pool = complete if complete else manifest_paths
    return min(pool, key=extension_manifest_sort_key)
