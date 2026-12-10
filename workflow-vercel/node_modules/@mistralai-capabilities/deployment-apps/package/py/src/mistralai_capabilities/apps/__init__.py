"""The Mistral Apps gateway seam.

``tokens`` holds the caller token, ``middleware`` reads it off API requests, and ``caller`` is the
provider that makes a caller's Mistral API calls spend it. ``credentials`` (API host) and
``mcp_credentials`` (MCP server) install that provider; each imports its web framework, so import
only the one for your host.
"""
