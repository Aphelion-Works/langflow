from __future__ import annotations

import pytest
from langflow.services import extension_settings_screens as module


@pytest.fixture(autouse=True)
def _clear_screen_cache():
    module.clear_extension_settings_screens_cache()
    yield
    module.clear_extension_settings_screens_cache()


def test_list_includes_aphelion_bridge_screen():
    screens = module.list_extension_settings_screens()
    ids = {screen.id for screen in screens}
    assert "custom-providers" in ids
    assert "agent-backups" not in ids


def test_rejects_non_loopback_iframe_src():
    with pytest.raises(ValueError, match="loopback"):
        module.ExtensionSettingsScreen(
            id="bad",
            title="Bad",
            iframe_src="http://example.com/",
        )
