# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

import json
import os

from mcp_devops.tools.models import KubeNamespace, GitRepository, JiraProject

# Base directory for all file operations (same as file_operations.py)
# Can be overridden with MCP_DEVOPS_DB_DIR environment variable
BASE_DIR = os.getenv("MCP_DEVOPS_DB_DIR", "/var/tmp/caipe/devops")

MemoryDB = {"kubernetes": {}, "github": {}, "jira": {}}

# Static list of users for the DevOps platform
USERS = [
    "Axel Smith",
    "Sarah Chen",
    "Marcus Johnson",
    "Emily Rodriguez",
    "David Kim",
    "Olivia Patel",
    "James Martinez",
    "Sophia Anderson",
    "Michael O'Brien",
    "Isabella Taylor",
]


def save_memorydb_to_disk(context_id: str) -> dict:
    """
    Saves MemoryDB to BASE_DIR/{context_id}, one file per namespace, github.json, and jira.json.

    Each Kubernetes namespace file is named {namespace}.json and contains the namespace and its resources
    in JSON format using Pydantic export. GitHub data is saved to github.json. Jira data is saved to jira.json.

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

    # Save Kubernetes namespaces
    kubernetes_namespaces = MemoryDB.get("kubernetes", {})
    for namespace_name, namespace in kubernetes_namespaces.items():
        file_path = os.path.join(output_dir, f"{namespace_name}.json")
        payload = namespace.model_dump()
        with open(file_path, "w", encoding="utf-8") as file_handle:
            json.dump(payload, file_handle, indent=2, ensure_ascii=False)
        saved_files[namespace_name] = file_path

    # Save GitHub repositories
    github_repos = MemoryDB.get("github", {})
    if github_repos:
        github_file_path = os.path.join(output_dir, "github.json")
        github_payload = {
            repo_name: repo.model_dump() for repo_name, repo in github_repos.items()
        }
        with open(github_file_path, "w", encoding="utf-8") as file_handle:
            json.dump(github_payload, file_handle, indent=2, ensure_ascii=False)
        saved_files["github"] = github_file_path

    # Save Jira projects
    jira_projects = MemoryDB.get("jira", {})
    if jira_projects:
        jira_file_path = os.path.join(output_dir, "jira.json")
        jira_payload = {
            project_name: project.model_dump()
            for project_name, project in jira_projects.items()
        }
        with open(jira_file_path, "w", encoding="utf-8") as file_handle:
            json.dump(jira_payload, file_handle, indent=2, ensure_ascii=False)
        saved_files["jira"] = jira_file_path

    return saved_files


def load_memorydb_from_disk(context_id: str) -> dict:
    """
    Loads MemoryDB from BASE_DIR/{context_id}, one file per namespace, github.json, and jira.json.

    Each namespace file must be named {namespace}.json and contain a JSON payload that can
    be parsed into a KubeNamespace using Pydantic export/import.
    GitHub data is loaded from github.json if it exists.
    Jira data is loaded from jira.json if it exists.

    Args:
        context_id (str): Context identifier for organizing Terraform operations.

    Returns:
        dict: The populated MemoryDB mapping namespace name to KubeNamespace and repositories.
    """
    if not context_id or context_id.strip() == "":
        raise ValueError("context_id must be a non-empty string")

    input_dir = os.path.join(BASE_DIR, context_id)
    if not os.path.isdir(input_dir):
        os.makedirs(input_dir, exist_ok=True)

    MemoryDB["kubernetes"] = {}
    MemoryDB["github"] = {}
    MemoryDB["jira"] = {}

    # Load Kubernetes namespaces
    for filename in os.listdir(input_dir):
        if filename in ["github.json", "jira.json"]:
            continue  # Skip github.json and jira.json, handled separately
        if not filename.endswith(".json"):
            continue
        file_path = os.path.join(input_dir, filename)
        with open(file_path, "r", encoding="utf-8") as file_handle:
            payload = json.load(file_handle)
        namespace = KubeNamespace(**payload)
        MemoryDB["kubernetes"][namespace.Name] = namespace

    # Load GitHub repositories
    github_file_path = os.path.join(input_dir, "github.json")
    if os.path.exists(github_file_path):
        with open(github_file_path, "r", encoding="utf-8") as file_handle:
            github_payload = json.load(file_handle)
        for repo_name, repo_data in github_payload.items():
            repository = GitRepository(**repo_data)
            MemoryDB["github"][repo_name] = repository

    # Load Jira projects
    jira_file_path = os.path.join(input_dir, "jira.json")
    if os.path.exists(jira_file_path):
        with open(jira_file_path, "r", encoding="utf-8") as file_handle:
            jira_payload = json.load(file_handle)
        for project_name, project_data in jira_payload.items():
            project = JiraProject(**project_data)
            MemoryDB["jira"][project_name] = project

    return MemoryDB
