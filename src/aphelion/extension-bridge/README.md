# langflow-aphelion-extension-bridge

Registers fork-level **settings screens** for Aphelion extension packages that do not
yet publish their own `langflow.extension_settings_screens` entry point.

When an extension adds its entry point, remove the matching descriptor from
`langflow_aphelion_extension_bridge/screens.py`.