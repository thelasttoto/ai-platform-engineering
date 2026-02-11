# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""File operations tools"""

import logging
import os


# Configure logging - use LOG_LEVEL from environment or default to INFO
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
numeric_level = getattr(logging, log_level, logging.INFO)
logging.basicConfig(level=numeric_level)
logger = logging.getLogger("mcp_tools")

# Base directory for all file operations
BASE_DIR = "/var/tmp/caipe/devops"


async def read_local_file(file_path: str, context_id: str = "default") -> str:
    """
    Allows the agent to read .tf files or configuration manifests to understand current logic.

    Args:
        file_path (str): The path to the file to read (e.g., a .tf Terraform file or configuration manifest).
        context_id (str, optional): Context identifier for organizing files. Defaults to "default".

    Returns:
        str: The contents of the file or an error message.

    Example:
        >>> await read_local_file("/path/to/main.tf", "project-123")
        "To be implemented"
    """
    logger.info(f"Reading local file: {file_path} with context_id: {context_id}")

    try:
        # Create context-specific directory path
        context_dir = os.path.join(BASE_DIR, context_id)

        # Get the filename from the path (strip leading slashes to avoid absolute path issues)
        filename = os.path.basename(file_path)

        # If file_path contains subdirectories, preserve them within the context_dir
        if os.path.dirname(file_path):
            # Remove leading slash if present
            relative_path = file_path.lstrip("/")
            full_path = os.path.join(context_dir, relative_path)
        else:
            full_path = os.path.join(context_dir, filename)

        # Check if file exists
        if not os.path.exists(full_path):
            error_msg = f"File not found: {full_path}"
            logger.error(error_msg)
            return f"Error: {error_msg}"

        # Check if it's a file (not a directory)
        if not os.path.isfile(full_path):
            error_msg = f"Path is not a file: {full_path}"
            logger.error(error_msg)
            return f"Error: {error_msg}"

        # Read content from file
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()

        logger.info(f"Successfully read {len(content)} bytes from {full_path}")
        return content

    except PermissionError as e:
        error_msg = f"Permission denied reading from {full_path}: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
    except OSError as e:
        error_msg = f"OS error reading from {full_path}: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
    except Exception as e:
        error_msg = f"Unexpected error reading from {full_path}: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def write_local_file(
    file_path: str, content: str, context_id: str = "default"
) -> str:
    """
    Enables the agent to generate or update code (e.g., creating a new Terraform resource block).

    Args:
        file_path (str): The path where the file should be written.
        content (str): The content to write to the file.
        context_id (str, optional): Context identifier for organizing files. Defaults to "default".

    Returns:
        str: A confirmation message or error message.

    Example:
        >>> await write_local_file("/path/to/main.tf", "resource \"aws_instance\" \"example\" {\\n  ami = \"ami-12345\"\\n}", "project-123")
     """
    logger.info(
        f"Writing to local file: {file_path} with content length: {len(content)} and context_id: {context_id}"
    )

    try:
        # Create context-specific directory path
        context_dir = os.path.join(BASE_DIR, context_id)
        os.makedirs(context_dir, exist_ok=True)

        # Get the filename from the path (strip leading slashes to avoid absolute path issues)
        filename = os.path.basename(file_path)

        # If file_path contains subdirectories, preserve them within the context_dir
        if os.path.dirname(file_path):
            # Remove leading slash if present
            relative_path = file_path.lstrip("/")
            full_path = os.path.join(context_dir, relative_path)
        else:
            full_path = os.path.join(context_dir, filename)

        # Create parent directories if they don't exist
        parent_dir = os.path.dirname(full_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
            logger.info(f"Ensured parent directory exists: {parent_dir}")

        # Write content to file
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

        logger.info(f"Successfully wrote {len(content)} bytes to {full_path}")
        return f"Successfully wrote file to {full_path}"

    except PermissionError as e:
        error_msg = f"Permission denied writing to {full_path}: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
    except OSError as e:
        error_msg = f"OS error writing to {full_path}: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
    except Exception as e:
        error_msg = f"Unexpected error writing to {full_path}: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"
