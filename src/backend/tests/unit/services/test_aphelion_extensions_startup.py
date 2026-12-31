from __future__ import annotations

from langflow.services import aphelion_extensions_startup
from lfx.base.models.unified_models.provider_queries import get_provider_all_variables


def test_register_llamacpp_extension_at_startup_loads_provider_variables():
    names = aphelion_extensions_startup.register_llamacpp_extension_at_startup()
    assert "llama.cpp" in names
    variables = get_provider_all_variables("llama.cpp")
    keys = {row["variable_key"] for row in variables}
    assert "LLAMACPP_BASE_URL" in keys
    assert "LLAMACPP_API_KEY" in keys
    base = next(row for row in variables if row["variable_key"] == "LLAMACPP_BASE_URL")
    assert base.get("options") == ["http://127.0.0.1:8080/v1"]
