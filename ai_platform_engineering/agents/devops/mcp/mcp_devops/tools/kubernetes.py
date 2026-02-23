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

# Kubernetes resource types
KubernetesResourceType = Literal[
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
]


async def kubernetes_get(
    resource_type: KubernetesResourceType,
    namespace: str,
    name: str = None,
    context_id: str = "default",
) -> str:
    """
    Gets Kubernetes resources from a namespace.

    Args:
        resource_type (Literal): The Kubernetes resource type (e.g., "pod", "deployment", "service").
        namespace (str): The Kubernetes namespace.
        name (str, optional): The resource name. Defaults to None (returns all resources of the type).
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: JSON formatted list of resources.

    Example:
        >>> await kubernetes_get("pod", "kube-system")
        >>> await kubernetes_get("deployment", "default", name="my-app")
    """
    logger.info(
        f"Getting Kubernetes resources: type={resource_type}, namespace={namespace}, name={name}, context_id={context_id}"
    )

    try:
        if not resource_type:
            error_msg = "Kubernetes resource type is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not namespace:
            error_msg = "Kubernetes namespace is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if namespace not in MemoryDB.get("kubernetes", {}) and namespace != "all":
            error_msg = f"Namespace '{namespace}' not found in MemoryDB"
            logger.error(error_msg)
            raise ValueError(error_msg)

        result = []
        kubernetes_ns = MemoryDB.get("kubernetes", {}).get(namespace)
        if kubernetes_ns:
            for resource in kubernetes_ns.Resources:
                if not _is_equal_type(resource_type, resource.Type):
                    continue
                if name and resource.Name != name:
                    continue
                result.append(resource.model_dump())

        logger.info(
            f"Found {len(result)} resources matching type '{resource_type}' in namespace '{namespace}'"
        )
        logger.debug(f"Resources found: {result}")
        return json.dumps(result, indent=2)

    except Exception as e:
        error_msg = f"Error getting Kubernetes resources: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def kubernetes_describe(
    resource_type: KubernetesResourceType,
    namespace: str,
    name: str,
    context_id: str = "default",
) -> str:
    """
    Describes a specific Kubernetes resource in detail.

    Args:
        resource_type (Literal): The Kubernetes resource type (e.g., "pod", "deployment", "service").
        namespace (str): The Kubernetes namespace.
        name (str): The resource name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: Detailed description of the resource.

    Example:
        >>> await kubernetes_describe("pod", "default", "my-app-pod")
    """
    logger.info(
        f"Describing Kubernetes resource: type={resource_type}, namespace={namespace}, name={name}, context_id={context_id}"
    )

    try:
        if not resource_type:
            error_msg = "Kubernetes resource type is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not namespace:
            error_msg = "Kubernetes namespace is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not name:
            error_msg = "Resource name is required for describe command"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Use kubernetes_get to fetch the resource
        resources_json = await kubernetes_get(
            resource_type, namespace, name, context_id
        )
        resources = json.loads(resources_json)

        if not resources:
            error_msg = f"Resource '{name}' of type '{resource_type}' not found in namespace '{namespace}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Return detailed description
        logger.info(f"Described resource '{name}' in namespace '{namespace}'")
        return json.dumps(resources[0], indent=2)

    except Exception as e:
        error_msg = f"Error describing Kubernetes resource: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def kubernetes_apply(
    manifest_path: str,
    namespace: str = "default",
    context_id: str = "default",
) -> str:
    """
    Applies a Kubernetes manifest file.

    Args:
        manifest_path (str): Path to the Kubernetes manifest file (YAML or JSON).
        namespace (str, optional): The Kubernetes namespace. Defaults to "default".
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: Result of the apply operation.

    Example:
        >>> await kubernetes_apply("/path/to/deployment.yaml", "production")
    """
    logger.info(
        f"Applying Kubernetes manifest: manifest_path={manifest_path}, namespace={namespace}, context_id={context_id}"
    )

    try:
        if not manifest_path:
            error_msg = "Manifest path is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # This is a simulation - actual implementation would parse and apply the manifest
        logger.warning(
            "kubernetes_apply is not fully implemented - this is a simulation"
        )
        return f"Note: kubernetes_apply is not fully implemented. Would apply manifest from '{manifest_path}' to namespace '{namespace}'"

    except Exception as e:
        error_msg = f"Error applying Kubernetes manifest: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def kubernetes_delete(
    resource_type: KubernetesResourceType,
    namespace: str,
    name: str,
    context_id: str = "default",
) -> str:
    """
    Deletes a Kubernetes resource.

    Args:
        resource_type (Literal): The Kubernetes resource type (e.g., "pod", "deployment", "service").
        namespace (str): The Kubernetes namespace.
        name (str): The resource name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: Result of the delete operation.

    Example:
        >>> await kubernetes_delete("deployment", "default", "my-app")
    """
    logger.info(
        f"Deleting Kubernetes resource: type={resource_type}, namespace={namespace}, name={name}, context_id={context_id}"
    )

    try:
        if not resource_type:
            error_msg = "Kubernetes resource type is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not namespace:
            error_msg = "Kubernetes namespace is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not name:
            error_msg = "Resource name is required for delete command"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # This is a simulation - actual implementation would delete from MemoryDB
        logger.warning(
            "kubernetes_delete is not fully implemented - this is a simulation"
        )
        return f"Note: kubernetes_delete is not fully implemented. Would delete {resource_type} '{name}' from namespace '{namespace}'"

    except Exception as e:
        error_msg = f"Error deleting Kubernetes resource: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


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
