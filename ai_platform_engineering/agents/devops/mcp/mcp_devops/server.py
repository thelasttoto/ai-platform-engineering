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

# Load environment variables
BASEDIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASEDIR, "../../../../../.env"))

# Configure logging - use LOG_LEVEL from environment or default to INFO
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
numeric_level = getattr(logging, log_level, logging.INFO)
logging.basicConfig(
    level=numeric_level,
    format="%(asctime)s - %(name)s - %(levelname)s - {%(pathname)s:%(lineno)d}: %(message)s",
)
logger = logging.getLogger(__name__)

from mcp_devops.tools.terraform import run_terraform_command
from mcp_devops.tools.file_operations import read_local_file, write_local_file
from mcp_devops.tools.bash import run_bash_script
from mcp_devops.tools.kubernetes import (
    kubernetes_get,
    kubernetes_describe,
    kubernetes_apply,
    kubernetes_delete,
)
from mcp_devops.tools.github import (
    github_create_repository,
    github_delete_repository,
    github_list_repository,
    github_create_branch,
    github_delete_branch,
    github_list_branch,
    github_push_branch,
    github_checkout,
    github_add,
    github_commit,
    github_log,
    github_set_secret,
    github_get_secrets,
    github_add_collaborator,
    github_remove_collaborator,
    github_list_collaborators,
    github_get_user,
    github_add_branch_protection,
    github_remove_branch_protection,
    github_list_branch_protections,
)
from mcp_devops.tools.jira import (
    jira_create_project,
    jira_delete_project,
    jira_list_projects,
    jira_create_task,
    jira_get_task,
    jira_get_task_description,
    jira_list_tasks,
    jira_update_task_status,
    jira_update_task,
    jira_link_project_to_repository,
)
from mcp_devops.memoryDB import load_memorydb_from_disk, MemoryDB, BASE_DIR


def main():
    logger.info("Starting DevOps MCP Server...")
    # Get MCP configuration from environment variables
    MCP_MODE = os.getenv("MCP_MODE", "http")

    # Get host and port for server
    MCP_HOST = os.getenv("MCP_HOST", "localhost")
    MCP_PORT = int(os.getenv("MCP_PORT", "18004"))

    logger.info(f"Starting MCP server in {MCP_MODE} mode on {MCP_HOST}:{MCP_PORT}")

    # Get server name from environment variables
    SERVER_NAME = os.getenv("SERVER_NAME", "DEVOPS")
    logger.info("*" * 80)
    logger.info(f"MCP Server name: {SERVER_NAME}")
    logger.info(f"Database directory: {BASE_DIR}")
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

    # Register Kubernetes tools
    mcp.tool()(kubernetes_get)
    mcp.tool()(kubernetes_describe)
    mcp.tool()(kubernetes_apply)
    mcp.tool()(kubernetes_delete)

    # Register GitHub tools
    mcp.tool()(github_create_repository)
    mcp.tool()(github_delete_repository)
    mcp.tool()(github_list_repository)
    mcp.tool()(github_create_branch)
    mcp.tool()(github_delete_branch)
    mcp.tool()(github_list_branch)
    mcp.tool()(github_push_branch)
    mcp.tool()(github_checkout)
    mcp.tool()(github_add)
    mcp.tool()(github_commit)
    mcp.tool()(github_log)
    mcp.tool()(github_set_secret)
    mcp.tool()(github_get_secrets)
    mcp.tool()(github_add_collaborator)
    mcp.tool()(github_remove_collaborator)
    mcp.tool()(github_list_collaborators)
    mcp.tool()(github_get_user)
    mcp.tool()(github_add_branch_protection)
    mcp.tool()(github_remove_branch_protection)
    mcp.tool()(github_list_branch_protections)

    # Register Jira tools
    mcp.tool()(jira_create_project)
    mcp.tool()(jira_delete_project)
    mcp.tool()(jira_list_projects)
    mcp.tool()(jira_create_task)
    mcp.tool()(jira_get_task)
    mcp.tool()(jira_get_task_description)
    mcp.tool()(jira_list_tasks)
    mcp.tool()(jira_update_task_status)
    mcp.tool()(jira_update_task)
    mcp.tool()(jira_link_project_to_repository)

    logger.info("Registered all DevOps MCP tools")

    # Run the MCP server
    mcp.run(transport=MCP_MODE.lower())


if __name__ == "__main__":
    load_memorydb_from_disk("default")  # Load MemoryDB from disk at startup
    logger.info("Loaded MemoryDB from disk")
    logger.info(
        f"Namespaces in MemoryDB: {list(MemoryDB.get('kubernetes', {}).keys())}"
    )
    main()
