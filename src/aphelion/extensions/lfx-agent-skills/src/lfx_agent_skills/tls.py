"""TLS defaults for outbound HTTPS clients."""

from __future__ import annotations

import ssl


def verified_ssl_context() -> ssl.SSLContext:
    """Return a context that validates server certificates and hostnames."""
    context = ssl.create_default_context()
    context.check_hostname = True
    context.verify_mode = ssl.CERT_REQUIRED
    return context