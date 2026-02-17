# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

import json
import os

from mcp_devops.tools.models import KubeNamespace

# Base directory for all file operations (same as file_operations.py)
BASE_DIR = "/var/tmp/caipe/devops"

MemoryDB = {"kubernetes": {}, "github": {}}


def save_memorydb_to_disk(context_id: str) -> dict:
    """
    Saves MemoryDB to BASE_DIR/{context_id}, one file per namespace.

    Each file is named {namespace}.json and contains the namespace and its resources
    in JSON format using Pydantic export.

    Args:
        context_id (str): Context identifier for organizing Terraform operations.

    Returns:
        dict: Mapping of namespace name to the saved file path.
    """
    if not context_id or context_id.strip() == "":
        raise ValueError("context_id must be a non-empty string")

    output_dir = os.path.join(BASE_DIR, context_id)
    os.makedirs(output_dir, exist_ok=True)

    saved_files = {}
    kubernetes_namespaces = MemoryDB.get("kubernetes", {})
    for namespace_name, namespace in kubernetes_namespaces.items():
        file_path = os.path.join(output_dir, f"{namespace_name}.json")
        payload = namespace.model_dump()
        with open(file_path, "w", encoding="utf-8") as file_handle:
            json.dump(payload, file_handle, indent=2, ensure_ascii=False)
        saved_files[namespace_name] = file_path

    return saved_files


def load_memorydb_from_disk(context_id: str) -> dict:
    """
    Loads MemoryDB from BASE_DIR/{context_id}, one file per namespace.

    Each file must be named {namespace}.json and contain a JSON payload that can
    be parsed into a KubeNamespace using Pydantic export/import.

    Args:
        context_id (str): Context identifier for organizing Terraform operations.

    Returns:
        dict: The populated MemoryDB mapping namespace name to KubeNamespace.
    """
    if not context_id or context_id.strip() == "":
        raise ValueError("context_id must be a non-empty string")

    input_dir = os.path.join(BASE_DIR, context_id)
    if not os.path.isdir(input_dir):
        os.makedirs(input_dir, exist_ok=True)

    MemoryDB["kubernetes"] = {}
    MemoryDB["github"] = {}

    for filename in os.listdir(input_dir):
        if not filename.endswith(".json"):
            continue
        file_path = os.path.join(input_dir, filename)
        with open(file_path, "r", encoding="utf-8") as file_handle:
            payload = json.load(file_handle)
        namespace = KubeNamespace(**payload)
        MemoryDB["kubernetes"][namespace.Name] = namespace

    return MemoryDB
