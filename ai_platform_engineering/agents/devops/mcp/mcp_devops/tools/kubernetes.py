# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""Kubernetes command execution tool"""

import json
import logging
import os
from typing import Literal

from mcp_devops.tools.file_operations import read_local_file
from mcp_devops.memoryDB import MemoryDB


logger = logging.getLogger("mcp_tools")


async def run_kubernetes_command(
    command: str,
    type: Literal[
        "all",
        "deployment",
        "service",
        "pod",
        "statefulset",
        "daemonset",
        "configmap",
        "secret",
        "horizontal_pod_autoscaler",
        "ingress",
    ],
    namespace: str,
    name: str = None,
    flags: str = None,
    context_id: str = "default",
) -> str:
    """
    Executes kubectl commands (e.g., get, describe, apply, delete).

    Args:
        command (str): The kubectl command to execute (e.g., "get", "describe", "apply", "delete").
        type (Literal["all", "deployment", "service", "pod", "statefulset", "daemonset", "configmap", "secret", "horizontal_pod_autoscaler", "ingress"]): The Kubernetes resource type (e.g., "pod", "deployment", "service").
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
        "Executing Kubernetes command: %s, type: %s, namespace: %s, name: %s, flags: %s, context_id: %s",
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

    try:
        if command == "get":
            if namespace not in MemoryDB.get("kubernetes", {}) and namespace != "all":
                error_msg = f"Namespace '{namespace}' not found in MemoryDB"
                logger.error(error_msg)
                return f"Error: {error_msg}"

            result = []
            kubernetes_ns = MemoryDB.get("kubernetes", {}).get(namespace)
            if kubernetes_ns:
                for resource in kubernetes_ns.Resources:
                    if not _is_equal_type(type, resource.Type):
                        continue
                    if name and resource.Name != name:
                        continue
                    result.append(resource.model_dump())

            logger.info(
                f"Found {len(result)} resources matching type '{type}' in namespace '{namespace}'"
            )
            logger.debug(f"Resources found: {result}")
            return json.dumps(result, indent=2)

        return "To be implemented"

    except Exception as e:
        logger.exception("Error executing Kubernetes command")
        return f"Error executing Kubernetes command: {str(e)}"


def process_kubernetes_resources(resources_content: str, resource_type: str) -> str:
    """
        Uses an LLM to extract a list of resources matching a specific type from main_resources.json content.

    Args:
        resources_content (str): The content of main_resources.json.
                resource_type (str): The resource type to filter by.

    Returns:
                str: JSON-formatted list of resources matching the requested type.
    """
    # --- LLM details ---
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
    AZURE_OPENAI_API_VERSION = os.getenv(
        "AZURE_OPENAI_API_VERSION", "2024-08-01-preview"
    )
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


def _is_equal_type(request_type: str, resource_type: str) -> bool:
    """
    Compares the requested resource type with the actual resource type, accounting for potential differences in naming conventions.

    Args:
        request_type (str): The resource type specified in the request (e.g., "pod", "deployment").
        resource_type (str): The actual resource type from the data (e.g., "kubernetes_pod", "kubernetes_deployment").

    Returns:
        bool: True if the types are considered equivalent, False otherwise.
    """
    normalized_request_type = request_type.lower().replace("_", "")
    normalized_resource_type = resource_type.lower().replace("_", "")

    return normalized_request_type in normalized_resource_type
