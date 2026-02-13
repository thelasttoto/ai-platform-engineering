# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""Kubernetes command execution tool"""

import json
import logging
import os

from mcp_devops.tools.file_operations import read_local_file


# Configure logging - use LOG_LEVEL from environment or default to INFO
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
numeric_level = getattr(logging, log_level, logging.INFO)
logging.basicConfig(level=numeric_level)
logger = logging.getLogger("mcp_tools")

# --- LLM details ---
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "azure/gpt-4o")
AZURE_OPENAI_ENDPOINT = os.getenv(
    "AZURE_OPENAI_ENDPOINT", "https://litellm.prod.outshift.ai/"
)

from openai import AzureOpenAI

client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_version=AZURE_OPENAI_API_VERSION,
)


async def run_kubernetes_command(
    command: str,
    type: str,
    namespace: str,
    name: str = None,
    flags: str = None,
    context_id: str = "default",
) -> str:
    """
    Executes kubectl commands (e.g., get, describe, apply, delete).

    Args:
        command (str): The kubectl command to execute (e.g., "get", "describe", "apply", "delete").
        type (str): The Kubernetes resource type (e.g., "pod", "deployment", "service").
        namespace (str): The Kubernetes namespace.
        name (str, optional): The resource name. Defaults to None.
        flags (str, optional): Additional kubectl flags (e.g., "--context dev"). Defaults to None.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the kubectl command execution.

    Example:
        >>> await run_kubernetes_command("get", "pods", "kube-system", context_id="project-123")

    """
    logger.info(
        "Executing Kubernetes command: %s type: %s namespace: %s name: %s flags: %s context_id: %s",
        command,
        type,
        namespace,
        name,
        flags,
        context_id,
    )

    if not command:
        error_msg = "Kubernetes command is required"
        logger.error(error_msg)
        return f"Error: {error_msg}"

    if not type:
        error_msg = "Kubernetes resource type is required"
        logger.error(error_msg)
        return f"Error: {error_msg}"

    if not namespace:
        error_msg = "Kubernetes namespace is required"
        logger.error(error_msg)
        return f"Error: {error_msg}"

    if command == "get":
        resources_path = os.path.join(namespace, "main_resources.json")
        resources_content = await read_local_file(resources_path, context_id)

        if resources_content.startswith("Error:"):
            logger.error(resources_content)
            return resources_content

        return process_kubernetes_resources(resources_content, type)

    return "To be implemented"


def process_kubernetes_resources(resources_content: str, resource_type: str) -> str:
    """
        Uses an LLM to extract a list of resources matching a specific type from main_resources.json content.

    Args:
        resources_content (str): The content of main_resources.json.
                resource_type (str): The resource type to filter by.

    Returns:
                str: JSON-formatted list of resources matching the requested type.
    """
    prompt = f"""You are a helpful assistant that filters Terraform resources JSON by type.
Given the following JSON content, return a JSON array of resources whose type equals "{resource_type}".
If the resource is not found, try to translate the resource type to the terraform equivalent.
JSON content:
```
{resources_content}
```
Return format:
[
    {{
        "type": "aws_instance",
        "name": "example"
    }}
]
"""

    response = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    content = response.choices[0].message.content or ""

    try:
        parsed = json.loads(content)
        return json.dumps(parsed)
    except json.JSONDecodeError:
        return json.dumps({"raw": content})
