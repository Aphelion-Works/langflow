"""Temporary settings-screen registrations for vendored Aphelion extensions."""

from __future__ import annotations


def collect_screens() -> list[dict]:
    return [
        {
            "id": "custom-providers",
            "title": "Custom model providers",
            "icon": "BrainCircuit",
            "kind": "native",
            "order": 45,
        },
    ]
