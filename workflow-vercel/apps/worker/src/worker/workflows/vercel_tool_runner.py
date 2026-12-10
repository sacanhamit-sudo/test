"""Run a single Vercel MCP connector tool on behalf of the triggering user."""

from typing import Any

import mistralai.workflows as workflows
import pydantic
from mistralai.workflows import Depends
from mistralai.workflows.plugins.mistralai.connectors import (
    ToolCallClient,
    connector,
    uses_connectors,
)

vercel = connector("01a26058-ee83-76e3-b64c-69a0838da767")


class VercelToolInput(pydantic.BaseModel):
    tool_name: str
    arguments: dict[str, Any] = pydantic.Field(default_factory=dict)


def _as_dict(result: Any) -> dict[str, Any]:
    if isinstance(result, dict):
        return result
    return {"raw": str(result)}


@workflows.activity(name="vercel-call-tool")
async def vercel_call_tool(
    tool_name: str,
    arguments: dict[str, Any],
    client: ToolCallClient = Depends(vercel),
) -> dict[str, Any]:
    """Call one Vercel connector tool and return its raw MCP result."""
    result = await client.call_tool(tool_name=tool_name, arguments=arguments)
    return _as_dict(result)


@workflows.workflow.define(name="vercel-tool-runner", on_behalf_of=True)
@uses_connectors(vercel)
class VercelToolRunnerWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, workflow_input: VercelToolInput) -> dict[str, Any]:
        return await vercel_call_tool(workflow_input.tool_name, workflow_input.arguments)
