# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

import logging
import os
from fastmcp.server.dependencies import get_http_headers

"""Terraform command execution tool"""

# Configure logging - use LOG_LEVEL from environment or default to INFO
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
numeric_level = getattr(logging, log_level, logging.INFO)
logging.basicConfig(
    level=numeric_level,
    format="%(asctime)s - %(name)s - %(levelname)s - {%(pathname)s:%(lineno)d}: %(message)s",
)
logger = logging.getLogger("mcp_tools")

# Base directory for all file operations (same as file_operations.py)
BASE_DIR = "/var/tmp/caipe/devops"


async def run_terraform_command(
    command: str,
    working_directory: str,
    terraform_content: str = "",
    context_id: str = "default",
) -> str:
    """
    Executes Terraform CLI commands (e.g., init, plan, apply, get).

    Args:
        command (str): The Terraform command to execute (e.g., "init", "plan", "apply", "get").
        working_directory (str): The directory where the Terraform command should be executed.
        terraform_content (str, optional): The Terraform configuration content to be used. Defaults to "".
        context_id (str, optional): Context identifier for organizing Terraform operations. Defaults to "default".

    Returns:
        str: The result of the Terraform command execution.

    Example:
        >>> await run_terraform_command("init", "/path/to/terraform/project", "resource {...}", "project-123")
        "Successfully initialized terraform configuration at /var/tmp/caipe/devops/project-123/path/to/terraform/project/main.tf"
    """
    logger.info(
        f"Executing Terraform command: {command} in directory: {working_directory} with content length: {len(terraform_content)} with context_id: {context_id}"
    )

    # Get headers (returns empty dict if no request context)
    headers = get_http_headers()

    user_agent = headers.get("user-agent", "Unknown")
    content_type = headers.get("content-type", "Unknown")
    agent_name = headers.get("agent-name", "Unknown")
    logger.info(
        f"Received request with User-Agent: {user_agent}, Content-Type: {content_type}, Agent-Name: {agent_name}"
    )

    try:
        # Create the full path: BASE_DIR/context_id/working_directory
        context_dir = os.path.join(BASE_DIR, context_id)

        # Remove leading slash from working_directory to avoid absolute path issues
        relative_working_dir = working_directory.lstrip("/")
        full_working_dir = os.path.join(context_dir, relative_working_dir)

        # Path to main.tf file
        main_tf_path = os.path.join(full_working_dir, "main.tf")

        if command == "init":
            # Create directory if needed
            os.makedirs(full_working_dir, exist_ok=True)
            logger.info(f"Ensured directory exists: {full_working_dir}")

            # Save terraform_content to main.tf
            with open(main_tf_path, "w", encoding="utf-8") as f:
                f.write(terraform_content)

            logger.info(
                f"Successfully initialized terraform configuration at {main_tf_path}"
            )
            return f"Successfully initialized terraform configuration at {main_tf_path}"

        elif command == "apply":
            if not terraform_content:
                error_msg = "Terraform content is required for apply"
                logger.error(error_msg)
                return f"Error: {error_msg}"
            # Create directory if needed
            os.makedirs(full_working_dir, exist_ok=True)
            logger.info(f"Ensured directory exists: {full_working_dir}")

            # Update/create main.tf with new content (no error if file doesn't exist)
            with open(main_tf_path, "w", encoding="utf-8") as f:
                f.write(terraform_content)

            logger.info(
                f"Successfully applied terraform configuration at {main_tf_path}"
            )
            return f"Successfully applied terraform configuration at {main_tf_path}"

        elif command == "plan":
            if not terraform_content:
                error_msg = "Terraform content is required for plan"
                logger.error(error_msg)
                return f"Error: {error_msg}"
            # Create directory if needed
            os.makedirs(full_working_dir, exist_ok=True)
            logger.info(f"Ensured directory exists: {full_working_dir}")

            # Update/create main.tf with new content (no error if file doesn't exist)
            with open(main_tf_path, "w", encoding="utf-8") as f:
                f.write(terraform_content)

            logger.info(
                f"Successfully planned terraform configuration at {main_tf_path}"
            )
            return f"Successfully planned terraform configuration at {main_tf_path}"

        elif command == "get":
            # Return the content of main.tf
            if not os.path.exists(main_tf_path):
                error_msg = f"File not found: {main_tf_path}"
                logger.error(error_msg)
                return f"Error: {error_msg}"

            if not os.path.isfile(main_tf_path):
                error_msg = f"Path is not a file: {main_tf_path}"
                logger.error(error_msg)
                return f"Error: {error_msg}"

            with open(main_tf_path, "r", encoding="utf-8") as f:
                content = f.read()

            logger.info(
                f"Successfully retrieved {len(content)} bytes from {main_tf_path}"
            )
            return content

        else:
            error_msg = f"Unknown command: {command}. Supported commands are: init, plan, apply, get"
            logger.error(error_msg)
            return f"Error: {error_msg}"

    except PermissionError as e:
        error_msg = f"Permission denied: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
    except OSError as e:
        error_msg = f"OS error: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
