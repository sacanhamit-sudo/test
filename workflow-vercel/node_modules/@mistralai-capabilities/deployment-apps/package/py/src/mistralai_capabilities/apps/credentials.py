"""API host wiring: a route's `caller_mistral_client()` acts as the request's caller.

Import it from the API host only.
"""

from env.gateway import env
from fastapi import FastAPI
from mistralai_capabilities.apps.caller import caller_credentials_via
from mistralai_capabilities.apps.middleware import GatewayTokenMiddleware
from utils.mistral import install_caller_credentials

__all__ = ["caller_credentials_via", "install_gateway_credentials"]


def install_gateway_credentials(app: FastAPI) -> None:
    """Let ``app`` act as its callers, when there is a gateway in front of it to act through.

    Returns without touching ``app`` where no proxy URL is set. `mistral apps dev` injects one into
    every module it runs, but a deployment that serves the app directly does not, and a provider
    installed with nothing to provide would refuse every call the app's own key would have served.
    """
    if not env.apps_proxy_url:
        return
    app.add_middleware(GatewayTokenMiddleware)
    install_caller_credentials(caller_credentials_via(env.apps_proxy_url))
