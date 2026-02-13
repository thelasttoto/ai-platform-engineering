# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""DevOps Agent implementation using common A2A base classes."""

import os
from typing import Literal
from pydantic import BaseModel

import os
from ioa_observe.sdk import Observe
from ioa_observe.sdk.decorators import agent
from ioa_observe.sdk.tracing import session_start

# Initialize Observe
Observe.init(
    app_name="devops",
    api_endpoint=os.getenv("OTLP_HTTP_ENDPOINT", "http://localhost:3000/api/public/otel"),
    headers={"Authorization": f"Basic {os.getenv('OTLP_HTTP_TOKEN', 'cGstbGYtNTA4MmNhZDctZjAyOS00MWNjLWFlNmYtMDI5OTc5ZmJhZDJiOnNrLWxmLTllN2YwYzFiLWM2ZjQtNDUyNy1iNmNiLTdjZTgwMDA4NmQ1Yw==')}"}
)

from ai_platform_engineering.utils.a2a_common.base_langgraph_agent import (
    BaseLangGraphAgent,
)
from ai_platform_engineering.utils.subagent_prompts import load_subagent_prompt_config
from cnoe_agent_utils.tracing import trace_agent_stream


class ResponseFormat(BaseModel):
    """Respond to the user in this format."""

    status: Literal["input_required", "completed", "error"] = "input_required"
    message: str


# Load prompt configuration from YAML
_prompt_config = load_subagent_prompt_config("devops")


class DevOpsAgent(BaseLangGraphAgent):
    """DevOps Agent for operations and automation assistance."""

    SYSTEM_INSTRUCTION = _prompt_config.get_system_instruction()

    RESPONSE_FORMAT_INSTRUCTION = _prompt_config.response_format_instruction

    def get_agent_name(self) -> str:
        """Return the agent's name."""
        return "devops"

    def get_system_instruction(self) -> str:
        """Return the system instruction for the agent."""
        return self.SYSTEM_INSTRUCTION

    def get_response_format_instruction(self) -> str:
        """Return the response format instruction."""
        return self.RESPONSE_FORMAT_INSTRUCTION

    def get_response_format_class(self) -> type[BaseModel]:
        """Return the response format class."""
        return ResponseFormat

    def get_mcp_http_config(self) -> dict | None:
        """Return HTTP MCP configuration for DevOps."""
        mcp_mode = os.getenv("MCP_MODE", "http").lower()

        if mcp_mode in ("http", "sse"):
            mcp_host = os.getenv("MCP_HOST", "localhost")
            mcp_port = os.getenv("MCP_PORT", "8000")

            return {
                "url": f"http://{mcp_host}:{mcp_port}/mcp/",
                "headers": {
                    "Agent-Name": self.get_agent_name(),
                },
            }
        return None

    def get_mcp_config(self, server_path: str) -> dict:
        """Return MCP configuration for DevOps (stdio mode not supported)."""
        raise NotImplementedError(
            "DevOps agent uses HTTP mode only. Use get_mcp_http_config() instead."
        )

    def get_tool_working_message(self) -> str:
        """Return message shown when calling tools."""
        return _prompt_config.tool_working_message

    def get_tool_processing_message(self) -> str:
        """Return message shown when processing tool results."""
        return _prompt_config.tool_processing_message

    @agent(name="devops-agent", description="devops agent")
    @trace_agent_stream("devops")
    async def stream(self, query: str, sessionId: str, trace_id: str = None):
        """
        Stream responses with devops-specific tracing.

        Overrides the base stream method to add agent-specific tracing decorator.
        """
        async for event in super().stream(query, sessionId, trace_id):
            yield event
