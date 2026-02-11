#!/usr/bin/env python3
# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""
DevOps MCP Server

This server provides a Model Context Protocol (MCP) interface for DevOps operations,
allowing large language models and AI assistants to interact with Terraform, files, and bash scripts.
"""

import logging
import os
from dotenv import load_dotenv
from fastmcp import FastMCP

from mcp_devops.tools.terraform import run_terraform_command
from mcp_devops.tools.file_operations import read_local_file, write_local_file
from mcp_devops.tools.bash import run_bash_script
from mcp_devops.tools.kubernetes import run_kubernetes_command

# Configure logging
# Setup logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - {%(pathname)s:%(lineno)d}: %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    # Load environment variables
    load_dotenv()

    # Get MCP configuration from environment variables
    MCP_MODE = os.getenv("MCP_MODE", "STDIO")

    # Get host and port for server
    MCP_HOST = os.getenv("MCP_HOST", "localhost")
    MCP_PORT = int(os.getenv("MCP_PORT", "8000"))

    logger.info(f"Starting MCP server in {MCP_MODE} mode on {MCP_HOST}:{MCP_PORT}")

    # Get server name from environment variables
    SERVER_NAME = os.getenv("SERVER_NAME", "DEVOPS")
    logger.info("*" * 80)
    logger.info(f"MCP Server name: {SERVER_NAME}")
    logger.info("*" * 80)

    # Create server instance
    if MCP_MODE.lower() in ["sse", "http"]:
        mcp = FastMCP(f"{SERVER_NAME} MCP Server", host=MCP_HOST, port=MCP_PORT)
    else:
        mcp = FastMCP(f"{SERVER_NAME} MCP Server")

    # Register Terraform tools
    mcp.tool()(run_terraform_command)

    # Register file operation tools
    mcp.tool()(read_local_file)
    mcp.tool()(write_local_file)

    # Register bash script execution tool
    mcp.tool()(run_bash_script)

    # Register Kubernetes command execution tool
    mcp.tool()(run_kubernetes_command)

    logger.info("Registered all DevOps MCP tools")

    # Run the MCP server
    mcp.run(transport=MCP_MODE.lower())


if __name__ == "__main__":
    main()
