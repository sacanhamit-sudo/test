"""MCP server wiring: a tool's `caller_mistral_client()` acts as the tool's caller.

A call without a gateway token is refused, including the agent's own calls under `mistral apps dev`.
Import it from the MCP host only.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from env.gateway import env
from fastmcp import FastMCP
from mistralai_capabilities.apps.caller import caller_credentials_via
from utils.mistral import CallerCredentialProvider, install_caller_credentials, installed_caller_credentials

__all__ = ["gateway_lifespan", "install_mcp_gateway_credentials"]


def install_mcp_gateway_credentials() -> CallerCredentialProvider | None:
    """Install the provider if there is a gateway (a proxy URL), and return it."""
    if not env.apps_proxy_url:
        return None
    provider = caller_credentials_via(env.apps_proxy_url)
    install_caller_credentials(provider)
    return provider


@asynccontextmanager
async def gateway_lifespan(_server: FastMCP) -> AsyncIterator[None]:
    """Install the provider while the server runs; then restore the previous one, unless it was replaced."""
    previous = installed_caller_credentials()
    provider = install_mcp_gateway_credentials()
    try:
        yield
    finally:
        if provider is not None and installed_caller_credentials() is provider:
            install_caller_credentials(previous)
