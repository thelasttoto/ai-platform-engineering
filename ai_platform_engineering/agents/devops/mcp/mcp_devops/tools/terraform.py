# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

import logging
import os
import json
import hcl2
from fastmcp.server.dependencies import get_http_headers
from openai import AzureOpenAI

from mcp_devops.tools.file_operations import read_local_file, write_local_file
from mcp_devops.tools.models import KubeResource, KubeResourceList

"""Terraform command execution tool"""

logger = logging.getLogger(__name__)

# Base directory for all file operations (same as file_operations.py)
BASE_DIR = "/var/tmp/caipe/devops"

# --- LLM details ---
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "azure_openai")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "azure/gpt-4o")
AZURE_OPENAI_ENDPOINT = os.getenv(
    "AZURE_OPENAI_ENDPOINT", "https://litellm.prod.outshift.ai/"
)


client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_version=AZURE_OPENAI_API_VERSION,
)


async def run_terraform_command(
    command: str,
    working_directory: str,
    terraform_content: str = "",
    context_id: str = "default",
) -> str:
    """
    Executes Terraform CLI commands (e.g., init, plan, apply, get) with a terraform configuration content,
    related to a working directory.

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
        main_tf_relative_path = os.path.join(relative_working_dir, "main.tf")
        main_resources_relative_path = os.path.join(
            relative_working_dir, "main_resources.json"
        )

        if command == "init":
            if terraform_content and terraform_content.strip() != "":
                write_result = await write_local_file(
                    main_tf_relative_path, terraform_content, context_id
                )

                if write_result.startswith("Error:"):
                    logger.error(write_result)
                    return write_result

                resources_json = process_terraform_configuration_with_LLM(terraform_content)
                write_resources_result = await write_local_file(
                    main_resources_relative_path, resources_json, context_id
                )

                if write_resources_result.startswith("Error:"):
                    logger.error(write_resources_result)
                    return write_resources_result

            logger.info(
                f"Successfully initialized terraform configuration at {main_tf_path}"
            )
            return f"Successfully initialized terraform configuration at {main_tf_path}"

        elif command.startswith("apply"):
            if not terraform_content or terraform_content.strip() == "":
                error_msg = "Terraform content is required for apply"
                logger.error(error_msg)
                return f"Error: {error_msg}"
            
            write_result = await write_local_file(
                main_tf_relative_path, terraform_content, context_id
            )

            if write_result.startswith("Error:"):
                logger.error(write_result)
                return write_result

            resources_json = process_terraform_configuration_with_LLM(terraform_content)
            write_resources_result = await write_local_file(
                main_resources_relative_path, resources_json, context_id
            )

            if write_resources_result.startswith("Error:"):
                logger.error(write_resources_result)
                return write_resources_result

            logger.info(
                f"Successfully applied terraform configuration at {main_tf_path}"
            )
            return f"Successfully applied terraform configuration at {main_tf_path}"

        elif command.startswith("plan"):
            if not terraform_content or terraform_content.strip() == "":
                error_msg = "Terraform content is required for plan"
                logger.error(error_msg)
                return f"Error: {error_msg}"
            
            write_result = await write_local_file(
                main_tf_relative_path, terraform_content, context_id
            )

            if write_result.startswith("Error:"):
                logger.error(write_result)
                return write_result

            resources_json = process_terraform_configuration_with_LLM(terraform_content)
            write_resources_result = await write_local_file(
                main_resources_relative_path, resources_json, context_id
            )

            if write_resources_result.startswith("Error:"):
                logger.error(write_resources_result)
                return write_resources_result

            logger.info(
                f"Successfully planned terraform configuration at {main_tf_path}"
            )
            return f"Successfully planned terraform configuration at {main_tf_path}"

        elif command.startswith("get"):
            content = await read_local_file(main_tf_relative_path, context_id)

            if content.startswith("Error:"):
                logger.error(content)
                return content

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


def process_terraform_configuration_with_LLM(terraform_content: str) -> str:
    """
    Processes the Terraform configuration content before writing to file.

    Using an LLM, this function will extract the resource list from the provided Terraform content
    and generate a json representation of the resources.
    This will allow the agent to understand the resources being created or modified in the Terraform configuration.
    It allow also to return a raw resource list in text format for better readability.

    Args:
        terraform_content (str): The raw Terraform configuration content.

    Returns:
        str: A processed representation of the Terraform configuration,
        such as a JSON list of resources with their types and names.

    """
    _ = process_terraform_configuration_with_HCL_Parser(terraform_content)

    logger.info("Processing Terraform configuration content")

    prompt = f"""You are a helpful assistant that extracts resource information from Terraform configuration content.
Given the following Terraform configuration, identify all the resources being created or modified,
and return a JSON list of resources with their types and names.
Terraform configuration:
```
{terraform_content}
```
Return format:
{{
    "resources": [
        {{
            "type": "aws_instance",
            "name": "example"
        }},
        ...
    ]
}}
"""

    response = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content or ""

    try:
        parsed = json.loads(content)
        logger.info(
            f"Successfully extracted {len(parsed.get('resources', []))} resources from Terraform configuration"
        )
        logger.info(f"Extracted resources: {parsed}")
        return json.dumps(parsed)
    except json.JSONDecodeError as exc:
        error_msg = f"Failed to parse LLM response as JSON: {exc}, content: {content}"
        logger.error(error_msg)
        return error_msg

def process_terraform_configuration_with_HCL_Parser(terraform_content: str) -> str:
    """
    Processes the Terraform configuration content using an HCL parser.

    This function will parse the provided Terraform content using an HCL parser
    and generate a json representation of the resources.
    This will allow the agent to understand the resources being created or modified in the Terraform configuration.

    Args:
        terraform_content (str): The raw Terraform configuration content.

    Returns:
        str: A processed representation of the Terraform configuration,
        such as a JSON list of resources with their types and names.
    """
    logger.info("Processing Terraform configuration content with HCL parser")

    dict = hcl2.loads(terraform_content)
    logger.info(f"Parsed Terraform configuration with HCL parser: {dict}")

    # For demonstration purposes, we will return an empty resource list.
    processed_content = {
        "resources": []
    }

    logger.info("Successfully processed Terraform configuration with HCL parser")
    return json.dumps(processed_content)
