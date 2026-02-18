# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""Jira command simulation tool"""

import json
import logging
from typing import Literal

from mcp_devops.memoryDB import MemoryDB, save_memorydb_to_disk
from mcp_devops.tools.models import JiraProject, JiraTask

logger = logging.getLogger(__name__)


async def run_jira_command(
    command: Literal[
        "create_project",
        "delete_project",
        "list_projects",
        "create_task",
        "get_task",
        "list_tasks",
        "update_status",
        "link_project_to_repository",
    ],
    project: str = None,
    task_id: str = None,
    title: str = None,
    description: str = None,
    status: Literal["backlog", "in_progress", "done", "rejected", "blocked"] = None,
    branch: str = None,
    repository: str = None,
    context_id: str = "default",
) -> str:
    """
    Simulates Jira commands for project and task management.

    Args:
        command (Literal): The Jira command to execute.
        project (str, optional): The project name.
        task_id (str, optional): The task ID.
        title (str, optional): The task title.
        description (str, optional): The task description.
        status (Literal, optional): The task status.
        branch (str, optional): The branch name in the linked GitHub repository.
        repository (str, optional): The repository name to link to a project.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await run_jira_command("create_project", project="my-project")
        >>> await run_jira_command("list_projects")
        >>> await run_jira_command("create_task", project="my-project", title="Fix bug", description="Fix critical bug")
        >>> await run_jira_command("list_tasks", project="my-project")
        >>> await run_jira_command("update_status", project="my-project", task_id="TASK-1", status="in_progress")
        >>> await run_jira_command("link_project_to_repository", project="my-project", repository="my-repo")
    """
    logger.info(
        f"Executing Jira command: {command}, project: {project}, task_id: {task_id}, title: {title}, status: {status}"
    )

    try:
        if command == "create_project":
            result = _create_project(project)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "delete_project":
            result = _delete_project(project)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "list_projects":
            return _list_projects()
        elif command == "create_task":
            result = _create_task(project, title, description, branch)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "get_task":
            return _get_task(project, task_id)
        elif command == "list_tasks":
            return _list_tasks(project)
        elif command == "update_status":
            result = _update_status(project, task_id, status)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "link_project_to_repository":
            result = _link_project_to_repository(project, repository)
            save_memorydb_to_disk(context_id)
            return result
        else:
            error_msg = f"Unknown command: {command}"
            logger.error(error_msg)
            return f"Error: {error_msg}"

    except Exception as e:
        error_msg = f"Error executing Jira command: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


def _create_project(project: str) -> str:
    """Creates a new Jira project."""
    if not project or project.strip() == "":
        error_msg = "Project name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if project in MemoryDB["jira"]:
        error_msg = f"Project '{project}' already exists"
        logger.error(error_msg)
        raise ValueError(error_msg)

    # Create new project
    new_project = JiraProject(
        Name=project,
        GithubRepository=None,
        Tasks={},
    )

    MemoryDB["jira"][project] = new_project
    logger.info(f"Created project '{project}'")
    return f"Successfully created project '{project}'"


def _delete_project(project: str) -> str:
    """Deletes an existing Jira project."""
    if not project or project.strip() == "":
        error_msg = "Project name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if project not in MemoryDB["jira"]:
        error_msg = f"Project '{project}' not found"
        logger.error(error_msg)
        raise ValueError(error_msg)

    del MemoryDB["jira"][project]
    logger.info(f"Deleted project '{project}'")
    return f"Successfully deleted project '{project}'"


def _list_projects() -> str:
    """Lists all Jira projects."""
    jira_projects = MemoryDB.get("jira", {})

    if not jira_projects:
        return "No projects found"

    # Format project list with details
    projects_info = []
    for project_name, project in jira_projects.items():
        task_count = len(project.Tasks)
        projects_info.append(
            {
                "Name": project_name,
                "GithubRepository": project.GithubRepository,
                "TaskCount": task_count,
            }
        )

    logger.info(f"Listed {len(projects_info)} projects")
    return json.dumps(projects_info, indent=2)


def _create_task(
    project: str, title: str, description: str = "", branch: str = None
) -> str:
    """Creates a new task in a project."""
    if not project or project.strip() == "":
        error_msg = "Project name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if not title or title.strip() == "":
        error_msg = "Task title is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if project not in MemoryDB["jira"]:
        error_msg = f"Project '{project}' not found"
        logger.error(error_msg)
        raise ValueError(error_msg)

    proj = MemoryDB["jira"][project]

    # Generate task ID
    task_count = len(proj.Tasks) + 1
    task_id = f"{project.upper()}-{task_count}"

    # Create new task
    new_task = JiraTask(
        Id=task_id,
        Title=title,
        Description=description or "",
        Status="backlog",
        Username="Axel Smith",
        Branch=branch,
    )

    proj.Tasks[task_id] = new_task
    logger.info(f"Created task '{task_id}' in project '{project}'")
    return f"Successfully created task '{task_id}' in project '{project}'"


def _get_task(project: str, task_id: str) -> str:
    """Gets details of a specific task."""
    if not project or project.strip() == "":
        error_msg = "Project name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if not task_id or task_id.strip() == "":
        error_msg = "Task ID is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if project not in MemoryDB["jira"]:
        error_msg = f"Project '{project}' not found"
        logger.error(error_msg)
        raise ValueError(error_msg)

    proj = MemoryDB["jira"][project]

    if task_id not in proj.Tasks:
        error_msg = f"Task '{task_id}' not found in project '{project}'"
        logger.error(error_msg)
        raise ValueError(error_msg)

    task = proj.Tasks[task_id]
    task_info = {
        "Id": task.Id,
        "Title": task.Title,
        "Description": task.Description,
        "Status": task.Status,
        "Username": task.Username,
        "Branch": task.Branch,
        "Project": project,
        "GithubRepository": proj.GithubRepository,
    }

    logger.info(f"Retrieved task '{task_id}' from project '{project}'")
    return json.dumps(task_info, indent=2)


def _list_tasks(project: str) -> str:
    """Lists all tasks in a project."""
    if not project or project.strip() == "":
        error_msg = "Project name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if project not in MemoryDB["jira"]:
        error_msg = f"Project '{project}' not found"
        logger.error(error_msg)
        raise ValueError(error_msg)

    proj = MemoryDB["jira"][project]

    if not proj.Tasks:
        return f"No tasks found in project '{project}'"

    # Format task list
    tasks_info = []
    for task_id, task in proj.Tasks.items():
        tasks_info.append(
            {
                "Id": task.Id,
                "Title": task.Title,
                "Status": task.Status,
                "Username": task.Username,
                "Branch": task.Branch,
            }
        )

    logger.info(f"Listed {len(tasks_info)} tasks from project '{project}'")
    return json.dumps(tasks_info, indent=2)


def _update_status(project: str, task_id: str, status: str) -> str:
    """Updates the status of a task."""
    if not project or project.strip() == "":
        error_msg = "Project name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if not task_id or task_id.strip() == "":
        error_msg = "Task ID is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if not status or status.strip() == "":
        error_msg = "Status is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    valid_statuses = ["backlog", "in_progress", "done", "rejected", "blocked"]
    if status not in valid_statuses:
        error_msg = f"Invalid status '{status}'. Valid statuses are: {', '.join(valid_statuses)}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if project not in MemoryDB["jira"]:
        error_msg = f"Project '{project}' not found"
        logger.error(error_msg)
        raise ValueError(error_msg)

    proj = MemoryDB["jira"][project]

    if task_id not in proj.Tasks:
        error_msg = f"Task '{task_id}' not found in project '{project}'"
        logger.error(error_msg)
        raise ValueError(error_msg)

    task = proj.Tasks[task_id]
    old_status = task.Status
    task.Status = status

    logger.info(
        f"Updated task '{task_id}' status from '{old_status}' to '{status}' in project '{project}'"
    )
    return f"Successfully updated task '{task_id}' status from '{old_status}' to '{status}'"


def _link_project_to_repository(project: str, repository: str) -> str:
    """Links a Jira project to a GitHub repository."""
    if not project or project.strip() == "":
        error_msg = "Project name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if not repository or repository.strip() == "":
        error_msg = "Repository name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if project not in MemoryDB["jira"]:
        error_msg = f"Project '{project}' not found"
        logger.error(error_msg)
        raise ValueError(error_msg)

    # Optional: Check if repository exists in GitHub
    if repository not in MemoryDB.get("github", {}):
        logger.warning(
            f"Repository '{repository}' not found in GitHub. Linking anyway."
        )

    proj = MemoryDB["jira"][project]
    old_repo = proj.GithubRepository
    proj.GithubRepository = repository

    if old_repo:
        logger.info(
            f"Updated project '{project}' repository from '{old_repo}' to '{repository}'"
        )
        return f"Successfully updated project '{project}' repository from '{old_repo}' to '{repository}'"
    else:
        logger.info(f"Linked project '{project}' to repository '{repository}'")
        return f"Successfully linked project '{project}' to repository '{repository}'"
