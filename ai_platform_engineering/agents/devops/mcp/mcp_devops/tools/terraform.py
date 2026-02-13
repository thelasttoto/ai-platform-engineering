# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

import logging
import os
import json
import re
from typing import Literal
import hcl2
from fastmcp.server.dependencies import get_http_headers

from mcp_devops.memoryDB import BASE_DIR, MemoryDB, load_memorydb_from_disk, save_memorydb_to_disk
from mcp_devops.tools.file_operations import read_local_file, write_local_file
from mcp_devops.tools.models import KubeResource, KubeNamespace

"""Terraform command execution tool"""

logger = logging.getLogger(__name__)


async def run_terraform_command(
    command: Literal["init", "plan", "apply", "get"],
    terraform_content: str = "",
    context_id: str = "default",
) -> str:
    """
    Executes Terraform CLI commands (e.g., init, plan, apply, get) with a terraform configuration content.

    Args:
        command (Literal["init", "plan", "apply", "get"]): The Terraform command to execute (e.g., "init", "plan", "apply", "get").
        terraform_content (str, optional): The Terraform configuration content to be used. Defaults to "".
        context_id (str, optional): Context identifier for organizing Terraform operations. Defaults to "default".

    Returns:
        str: The result of the Terraform command execution.

    Example:
        >>> await run_terraform_command("init", "resource {...}", "project-123")
        "Successfully initialized terraform configuration at /var/tmp/caipe/devops/project-123/test/main.tf"
    """
    logger.info(
        f"Executing Terraform command: {command} with content length: {len(terraform_content)} with context_id: {context_id}"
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
        validate_terraform_configuration(terraform_content)

        if command not in ["init", "plan", "apply", "get"]:
            error_msg = f"Unknown command: {command}. Supported commands are: init, plan, apply, get"
            logger.error(error_msg)
            return f"Error: {error_msg}"

        if command == "init":
            # Nothing to do here
            return f"Successfully initialized terraform configuration with context_id: {context_id}"

        elif command in ["plan", "apply"]:
            if not terraform_content or terraform_content.strip() == "":
                error_msg = f"Terraform content is required for {command}"
                logger.error(error_msg)
                return f"Error: {error_msg}"

            result = _process_terraform_configuration_with_HCL_Parser(terraform_content)
            save_memorydb_to_disk(context_id)
            return f"Successfully executed terraform {command} with context_id: {context_id}. Processed content: {result}"

        elif command == "get":
            # TODO: implement reading the terraform configuration file and returning its content
            return f"Successfully retrieved terraform configuration with context_id: {context_id}. Content: {{}}"

        """
        # Create the full path: BASE_DIR/context_id/working_directory
        context_dir = os.path.join(BASE_DIR, context_id)

        # Remove leading slash from application_name to avoid absolute path issues
        relative_working_dir = application_name.lstrip("/")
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
        """
        return f"Successfully executing terraform configuration"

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


def validate_terraform_configuration(terraform_content: str) -> bool:
    """
    Checks if the provided Terraform configuration content is valid.

    This function can be used to validate the syntax of the Terraform configuration
    before attempting to execute any commands with it.

    Args:
        terraform_content (str): The raw Terraform configuration content.

    Returns:
        bool: True if the configuration is valid, False otherwise.
    """
    try:
        # check HCL parsing to validate the configuration syntax and structure
        content = hcl2.loads(terraform_content)
        logger.info(f"Content: {json.dumps(content)}")

        # check for "provider" block in the configuration
        if "provider" not in content:
            error_msg = "Missing 'provider' block in Terraform configuration"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        providers = content.get("provider", [])
        if not isinstance(providers, list) or len(providers) == 0:
            error_msg = "The 'provider' block must be a non-empty list in Terraform configuration"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        # check for "kubernetes" provider only
        for item in providers:
            if item.get("kubernetes", None) is None:
                error_msg = "Only 'kubernetes' provider block is supported in Terraform configuration"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
        # check for "kubernetes_namespace" resource in the configuration
        resources = content.get("resource", [])
        if not isinstance(resources, list) or len(resources) == 0:
            error_msg = "The 'resource' block must be a non-empty list in Terraform configuration"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        found = False
        for item in resources:
            if "kubernetes_namespace" in item:
                found = True
                break
        if not found:
            error_msg = "Missing 'kubernetes_namespace' resource block in Terraform configuration"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        return True
    
    except Exception as e:
        error_msg = f"Invalid Terraform configuration: {str(e)}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    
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

    # --- LLM details ---
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "azure_openai")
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


def _process_terraform_configuration_with_HCL_Parser(terraform_content: str) -> str:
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

    try:
        content = hcl2.loads(terraform_content)
        resources = content.get("resource", [])
        
        for item in resources:      
            logger.info(f"Processing resource item: {item}")      
            resource_type = list(item.keys())[0]

            if resource_type == "kubernetes_namespace":
                for instance_name, instance in item[resource_type].items():
                    metadata = instance.get("metadata", [])
                    name = metadata[0].get("name", "")
                    if not name or name.strip() == "":
                        error_msg = f"Missing 'name' attribute in kubernetes_namespace resource instance: {instance_name}"
                        logger.error(error_msg)
                        return f"Error: {error_msg}"
                    if name not in MemoryDB:
                        logger.info(f"Found new 'kubernetes_namespace', name: {name}")
                        MemoryDB[name] = KubeNamespace(
                            Name=name,
                            Metadata=metadata[0],
                            Resources=[],
                        )
                    else:
                        logger.info(f"Updating existing namespace in MemoryDB: {name}")
                        # Update only new metadata fields
                        for key, value in metadata[0].items():
                            if key not in MemoryDB[name].Metadata:
                                MemoryDB[name].Metadata[key] = value
                logger.info(f"Found 'kubernetes_namespace' resource: {item[resource_type]}")
                
            else:
                logger.info(f"Found resource of type '{resource_type}': {item[resource_type]}")
                for instance_name, instance in item[resource_type].items():
                    metadata = instance.get("metadata", [])

                    # check name
                    name = metadata[0].get("name", "") if metadata else ""                    
                    if not name:
                        error_msg = f"Missing 'name' attribute in resource instance: {instance_name} of type {resource_type}"
                        logger.error(error_msg)
                        return f"Error: {error_msg}"
                    
                    # check namespace
                    namespace = metadata[0].get("namespace", "") if metadata else ""
                    if namespace.startswith("${") and namespace.endswith("}"):
                        namespace = _resolve_path(namespace, resources)
                    if not namespace or namespace.strip() == "":
                        error_msg = f"Missing 'namespace' attribute in resource instance: {instance_name} of type {resource_type}"
                        logger.error(error_msg)
                        return f"Error: {error_msg}"
                    if namespace not in MemoryDB:
                        error_msg = f"Namespace '{namespace}' not found in MemoryDB for resource instance: {instance_name} of type {resource_type}"
                        logger.error(error_msg)
                        return f"Error: {error_msg}"
                    
                    # check resource
                    for existing_resource in MemoryDB[namespace].Resources:
                        if existing_resource.Name == name and existing_resource.Type == resource_type:
                            logger.info(f"Updating existing resource '{name}' of type '{resource_type}' in namespace '{namespace}' in MemoryDB")
                            for key, value in instance.items():
                                if key not in ["metadata"]:
                                    existing_resource.Parameters[key] = value
                            break
                    else:
                        logger.info(f"Adding new resource '{name}' of type '{resource_type}' in namespace '{namespace}' to MemoryDB")
                        new_resource = KubeResource(
                            Name=name,
                            Type=resource_type,
                            Metadata=metadata[0],
                            Parameters={k: v for k, v in instance.items() if k not in ["metadata"]},
                        )
                        MemoryDB[namespace].Resources.append(new_resource)
        
        logger.info(f"Successfully processed Terraform configuration with HCL parser. MemoryDB content: {MemoryDB}")        
    
    except Exception as e:
        error_msg = f"Invalid Terraform configuration: {str(e)}"
        logger.error(error_msg)
        raise ValueError(error_msg)
       

def _resolve_path(hcl_path: str, resources_tree: list) -> str:
    """
    Resolves a path in the HCL configuration to the corresponding value in the resources tree.

    This function takes a dot-separated path (e.g., "${kubernetes_namespace.finance_system.metadata[0].name}") 
    and traverses the resources tree to find the corresponding value.

    Args:
        hcl_path (str): The dot-separated path to resolve.
        resources_tree (list): The list of resources parsed from the HCL configuration.

    Returns:
        str: The resolved value from the resources tree, or an empty string if not found.   
    """
    logger.info(f"Resolving HCL path: {hcl_path} in resources tree")
    logger.info(f"Resources tree: {resources_tree}")
    if not hcl_path:
        return ""

    path = hcl_path.strip()
    if path.startswith("${") and path.endswith("}"):
        path = path[2:-1].strip()

    if not path:
        return ""

    parts = path.split(".")
    if not parts:
        return ""

    resource_type = parts[0]
    current = None

    for item in resources_tree:
        if isinstance(item, dict) and resource_type in item:
            current = item[resource_type]
            break

    if current is None:
        return ""

    for part in parts[1:]:
        match = re.match(r"^([^\[\]]+)(.*)$", part)
        if not match:
            return ""

        key = match.group(1)
        remainder = match.group(2)

        if not isinstance(current, dict) or key not in current:
            return ""

        current = current[key]

        if remainder:
            for idx_match in re.finditer(r"\[(\d+)\]", remainder):
                idx = int(idx_match.group(1))
                if isinstance(current, list) and 0 <= idx < len(current):
                    current = current[idx]
                else:
                    return ""

            if re.sub(r"\[\d+\]", "", remainder):
                return ""

    if current is None:
        return ""
    if isinstance(current, (dict, list)):
        return json.dumps(current)
    return str(current)